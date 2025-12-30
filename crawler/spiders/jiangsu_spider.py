import json
import urllib.parse
from datetime import datetime
from crawler.spiders.epoint_base import BaseEpointSpider
from crawler.storage.sqlite_writer import SqliteWriter


class JiangsuSpider(BaseEpointSpider):
    name = "jiangsu_ggzy"
    site_id = "jiangsu"
    CATEGORY_MAP = {
        "003001": "Procurement",
        "003002": "Construction",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.writer = SqliteWriter()

    def parse(self, response):
        text = response.text or ""
        try:
            data = json.loads(text)
        except Exception:
            return
        records = []
        if isinstance(data, dict):
            result = data.get("result")
            if isinstance(result, dict):
                v = result.get("records")
                if isinstance(v, list) and v:
                    records = v
        count = 0
        for it in records:
            if not isinstance(it, dict):
                continue
            title = it.get("title") or ""
            publish_date = it.get("infodate") or it.get("publishDate") or it.get("date") or ""
            link = it.get("linkurl") or it.get("url") or it.get("href") or ""
            if link and not urllib.parse.urlparse(link).netloc:
                link = urllib.parse.urljoin("http://jsggzy.jszwfw.gov.cn", link)
            if title and publish_date and link:
                category = str(response.meta.get("category") or "")
                industry = self.CATEGORY_MAP.get(category)
                sub_type = self.detect_sub_type(title, category=category, industry=industry)
                record = {
                    "id": self.site_id + "|" + link,
                    "site_id": self.site_id,
                    "title": title,
                    "publish_date": str(publish_date),
                    "url": link,
                    "create_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                    "sub_type": sub_type,
                    "industry": industry or "",
                    "location": "江苏省",
                    "source_seed": json.dumps(response.meta.get("seed") or {}, ensure_ascii=False),
                }
                self.writer.write_item(record)
                yield record
                count += 1
        self.logger.info(f"jiangsu items={count} status={response.status}")
        return
