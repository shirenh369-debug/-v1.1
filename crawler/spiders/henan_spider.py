import scrapy
import json
from crawler.spiders.epoint_base import BaseEpointSpider
from crawler.storage.sqlite_writer import SqliteWriter
from datetime import datetime
import urllib.parse


class HenanSpider(BaseEpointSpider):
    name = "henan_ggzy"
    site_id = "henan"
    CATEGORY_MAP = {
        "002001": "Construction",
        "002002": "Procurement",
    }
    custom_settings = {
        "DOWNLOAD_DELAY": 2,
        "RANDOMIZE_DOWNLOAD_DELAY": False,
        "CONCURRENT_REQUESTS": 1,
        "RETRY_TIMES": 1,
        "CLOSESPIDER_PAGECOUNT": 5,
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.writer = SqliteWriter()

    def parse(self, response):
        text = response.text or ""
        try:
            data = json.loads(text)
        except Exception:
            self.logger.info(text)
            return
        items = []
        if isinstance(data, dict):
            custom = data.get("custom")
            if isinstance(custom, dict):
                v = custom.get("infodata")
                if isinstance(v, list) and v:
                    items = v
            if not items:
                for key in ("pageInfoList", "list", "rows", "datas", "data"):
                    v = data.get(key)
                    if isinstance(v, list) and v:
                        items = v
                        break
        if not items and isinstance(data, list):
            items = data
        count = 0
        for it in items:
            if not isinstance(it, dict):
                continue
            title = it.get("title") or it.get("infoTitle") or it.get("customtitle") or it.get("name") or ""
            publish_date = it.get("infodate") or it.get("publishTime") or it.get("publishDate") or it.get("date") or ""
            link = it.get("infourl") or it.get("url") or it.get("infoUrl") or it.get("href") or ""
            if link and not urllib.parse.urlparse(link).netloc:
                link = urllib.parse.urljoin("https://hnsggzyjy.henan.gov.cn/", link)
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
                    "location": "河南省",
                    "source_seed": json.dumps(response.meta.get("seed") or {}, ensure_ascii=False),
                }
                self.writer.write_item(record)
                yield record
                count += 1
        if count == 0:
            self.logger.info(text)
        self.logger.info(f"henan items={count} status={response.status}")

HenanGgzySpider = HenanSpider
