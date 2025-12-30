import json
import uuid
import requests


class DorisPipeline:
    @classmethod
    def from_crawler(cls, crawler):
        p = cls()
        s = crawler.settings
        p.host = s.get("DORIS_HOST", "http://192.168.3.72:8030")
        p.db = s.get("DORIS_DB", "crawler_dev")
        p.table = s.get("DORIS_TABLE", "unified_announcements")
        p.user = s.get("DORIS_USER", "root")
        p.password = s.get("DORIS_PASS", "zjsj123")
        p.buffer_size = int(s.get("DORIS_PIPELINE_BUFFER", 100))
        return p

    def open_spider(self, spider):
        self.buf = []

    def process_item(self, item, spider):
        d = dict(item)
        t = str(d.get("type") or "")
        route = {
            "plan_notice": "tender_plans",
            "tender_notice": "tender_notices",
            "candidate_notice": "candidate_notices",
            "bid_result": "bid_results",
            "contract_notice": "contracts",
        }
        table = route.get(t)
        if table:
            self._flush_single(d, table=table)
            return item
        self.buf.append(d)
        if len(self.buf) >= self.buffer_size:
            self._flush(spider)
        return item

    def close_spider(self, spider):
        if self.buf:
            self._flush(spider)

    def _flush(self, spider):
        if not self.buf:
            return
        url = f"{self.host}/api/{self.db}/{self.table}/_stream_load"
        payload = "\n".join(json.dumps(x, ensure_ascii=False) for x in self.buf)
        headers = {
            "label": f"ggzy-{uuid.uuid4().hex}",
            "format": "json",
            "read_json_by_line": "true",
            "strict_mode": "true",
            "Expect": "100-continue",
        }
        r = requests.put(url, data=payload.encode("utf-8"), headers=headers, auth=(self.user, self.password), allow_redirects=False, timeout=30)
        if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
            loc = r.headers["Location"]
            r = requests.put(loc, data=payload.encode("utf-8"), headers=headers, auth=(self.user, self.password), allow_redirects=False, timeout=30)
        print(f"[DorisPipeline] load status={r.status_code} body={r.text[:200]}")
        if r.status_code < 200 or r.status_code >= 300:
            raise RuntimeError(f"stream load failed: {r.status_code} {r.text[:200]}")
        ok = True
        try:
            resp = r.json()
            st = resp.get("Status")
            if isinstance(st, str) and st.lower() != "success":
                ok = False
        except Exception:
            pass
        if not ok:
            raise RuntimeError(f"stream load failed: {r.text[:200]}")
        self.buf = []

    def _flush_single(self, record: dict, table: str):
        url = f"{self.host}/api/{self.db}/{table}/_stream_load"
        payload = json.dumps(record, ensure_ascii=False)
        headers = {
            "label": f"ggzy-{uuid.uuid4().hex}",
            "format": "json",
            "read_json_by_line": "true",
            "strict_mode": "true",
            "Expect": "100-continue",
        }
        r = requests.put(url, data=(payload + "\n").encode("utf-8"), headers=headers, auth=(self.user, self.password), allow_redirects=False, timeout=30)
        if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
            loc = r.headers["Location"]
            r = requests.put(loc, data=(payload + "\n").encode("utf-8"), headers=headers, auth=(self.user, self.password), allow_redirects=False, timeout=30)
        print(f"[DorisPipeline] single load status={r.status_code} body={r.text[:200]}")
        if r.status_code < 200 or r.status_code >= 300:
            raise RuntimeError(f"stream load failed: {r.status_code} {r.text[:200]}")
        try:
            resp = r.json()
            st = resp.get("Status")
            if isinstance(st, str) and st.lower() != "success":
                raise RuntimeError(f"stream load failed: {r.text[:200]}")
        except Exception:
            pass
