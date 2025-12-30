import os
import re
import sqlite3
import hashlib
import subprocess
import json
from datetime import datetime
import scrapy
from scrapy.http import TextResponse
from crawler.spiders.base_spider import BaseSpider
from crawler.parsers.henan_parser import HenanParser
from crawler.storage.sqlite_writer import SqliteWriter


class HenanDetailSpider(BaseSpider):
    name = "henan_detail"
    site_id = "hnsggzyjy.henan.gov.cn"
    custom_settings = {
        "DOWNLOAD_DELAY": 2,
        "RANDOMIZE_DOWNLOAD_DELAY": False,
        "CONCURRENT_REQUESTS": 2,
        "RETRY_TIMES": 1,
        "CLOSESPIDER_PAGECOUNT": 20,
    }

    def _db_path(self) -> str:
        base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base, "data.sqlite")

    def _get_pending(self, limit: int = 20):
        conn = sqlite3.connect(self._db_path())
        try:
            cur = conn.cursor()
            try:
                cur.execute(
                    "SELECT id,url,publish_date,title,sub_type FROM announcements WHERE site_id=? AND status='pending' ORDER BY create_time DESC LIMIT ?",
                    (self.site_id, limit),
                )
            except Exception:
                cur.execute(
                    "SELECT id,url,publish_date,title,sub_type FROM announcements WHERE site_id=? ORDER BY create_time DESC LIMIT ?",
                    (self.site_id, limit),
                )
            rows = cur.fetchall()
            return [{"id": r[0], "url": r[1], "publish_date": r[2], "title": r[3], "sub_type": r[4] if len(r) > 4 else None} for r in rows]
        finally:
            conn.close()

    def start_requests(self):
        self._wait_for_rate_limit()
        self._ensure_table()
        self._parser = HenanParser()
        self._writer = SqliteWriter()
        for rec in self._get_pending(20):
            yield scrapy.Request(url=rec["url"], callback=self.parse, meta={"rec": rec}, dont_filter=True)
        return []

    def _categorize(self, url: str) -> str:
        m = re.search(r"/(\d{6})/", url)
        if m:
            return m.group(1)
        return "misc"

    def _make_path(self, *, url: str, publish_date: str, rec_id: str) -> str:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        category = self._categorize(url)
        date_part = publish_date if isinstance(publish_date, str) and publish_date else datetime.today().date().isoformat()
        file_id = hashlib.sha256(url.encode("utf-8")).hexdigest()
        dirp = os.path.join(base, "data", "html", category, date_part)
        os.makedirs(dirp, exist_ok=True)
        return os.path.join(dirp, f"{file_id}.html")

    def _write_file(self, path: str, body: bytes):
        with open(path, "wb") as f:
            f.write(body)

    def _update_db(self, *, rec_id: str, html_path: str):
        conn = sqlite3.connect(self._db_path())
        try:
            conn.execute("UPDATE announcements SET html_path=?, status='done' WHERE id=?", (html_path, rec_id))
            conn.commit()
        finally:
            conn.close()

    def _ensure_table(self):
        conn = sqlite3.connect(self._db_path())
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS announcements (
                    id TEXT PRIMARY KEY,
                    site_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    publish_date TEXT NOT NULL,
                    url TEXT NOT NULL,
                    create_time TEXT NOT NULL,
                    sub_type TEXT NOT NULL,
                    html_path TEXT,
                    status TEXT NOT NULL DEFAULT 'pending'
                )
                """
            )
            conn.commit()
        finally:
            conn.close()
    def parse(self, response):
        rec = response.meta.get("rec") or {}
        url = rec.get("url") or response.url
        path = self._make_path(url=url, publish_date=rec.get("publish_date") or "", rec_id=rec.get("id") or "")
        self._write_file(path, response.body or b"")
        parsed = self._parser.parse(response.text or "", base_url=url, sub_type=rec.get("sub_type"))
        attachments_json = json.dumps(parsed.get("attachments") or [], ensure_ascii=False)
        if rec.get("id"):
            self._writer.update_detail_status(
                rec_id=rec["id"],
                status="done",
                html_path=path,
                content_text=parsed.get("content_text") or "",
                win_amount_raw=(parsed.get("win_amount_raw") or "") if parsed.get("win_amount_raw") is not None else None,
                win_amount_value=parsed.get("win_amount_value"),
                project_manager=parsed.get("project_manager") or "",
                attachments=attachments_json,
            )
        self.logger.info(f"detail saved: {path}")
        item = {
            "id": rec.get("id") or "",
            "site_id": self.site_id,
            "title": rec.get("title") or "",
            "publish_date": rec.get("publish_date") or "",
            "url": url,
            "create_time": datetime.utcnow().isoformat(timespec="seconds") + "Z",
            "sub_type": rec.get("sub_type") or "unknown",
            "status": "done",
            "html_path": path,
            "content_text": parsed.get("content_text") or "",
            "win_amount": (parsed.get("win_amount_raw") or "") if parsed.get("win_amount_raw") is not None else "",
            "win_amount_value": parsed.get("win_amount_value"),
            "project_manager": parsed.get("project_manager") or "",
            "attachments": attachments_json,
        }
        yield item

    def handle_error(self, failure):
        try:
            req = failure.request
            rec = req.meta.get("rec") or {}
            url = rec.get("url") or req.url
            out = subprocess.check_output(["curl", "-s", "-k", url], timeout=30)
            text = out.decode("utf-8", errors="ignore")
            resp = TextResponse(url=url, body=text.encode("utf-8"), encoding="utf-8")
            resp.request = req
            self.parse(resp)
        except Exception as e:
            self.logger.error(repr(e))
