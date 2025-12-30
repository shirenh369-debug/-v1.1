import json
import urllib.parse
from datetime import datetime
from scrapy.http import Request
from crawler.spiders.epoint_base import BaseEpointSpider
from crawler.storage.sqlite_writer import SqliteWriter


class YanchengSpider(BaseEpointSpider):
    name = "yancheng_ggzy"
    site_id = "yancheng"
    CATEGORY_MAP = {"transactionInfo-1": "Construction"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.writer = SqliteWriter()

    def parse(self, response):
        text = response.text or ""
        try:
            data = json.loads(text)
        except Exception:
            return
        items = []
        if isinstance(data, dict):
            d = data.get("data")
            if isinstance(d, dict):
                rec = d.get("records")
                if isinstance(rec, list):
                    items = rec
        for it in items:
            if not isinstance(it, dict):
                continue
            title = it.get("title") or ""
            publish_date = it.get("publishTime") or it.get("publishDate") or it.get("date") or ""
            iid = it.get("id")
            link = ""
            if iid:
                link = urllib.parse.urljoin("https://ycggzy.jszwfw.gov.cn/", f"/detail?id={iid}")
            if title and link:
                category = str(response.meta.get("category") or "transactionInfo-1")
                industry = self.CATEGORY_MAP.get(category)
                sub_type = response.meta.get("sub_type") or self.detect_sub_type(title, category=category, industry=industry)
                record = {
                    "id": self.site_id + "|" + link,
                    "site_id": self.site_id,
                    "title": title,
                    "publish_date": str(publish_date),
                    "url": link,
                    "create_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                    "sub_type": sub_type,
                    "industry": industry or "",
                    "location": "江苏省盐城市",
                    "source_seed": json.dumps(response.meta.get("seed") or {}, ensure_ascii=False),
                }
                self.writer.write_item(record)
                yield record
                yield Request(link, callback=self.parse_detail, meta={"base": record, "use_browser": True, "cookie": ""}, dont_filter=True)

    def parse_detail(self, response):
        yield from super().parse_detail(response)
