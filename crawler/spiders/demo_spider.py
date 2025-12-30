from scrapy.http import HtmlResponse
from crawler.spiders.base_spider import BaseSpider
from crawler.services.fingerprint import generate_fingerprint
from crawler.services.dedup import is_duplicate
from crawler.storage.snapshot_store import save_html_snapshot
from crawler.storage.doris_writer import write_announcement


class DemoSpider(BaseSpider):
    name = "demo"
    site_id = "demo_site"
    parser_version = "v1"

    def start_requests(self):
        html = "<html><body><div>demo list</div></body></html>"
        url = "https://example.com/list.html"
        response = HtmlResponse(url=url, body=html.encode("utf-8"), encoding="utf-8")
        self.parse_list(response)

    def parse_list(self, response):
        detail_url = "https://example.com/notice/123.html?utm=1"
        html = "<html><body><h1>Demo Project</h1></body></html>"
        detail_response = HtmlResponse(
            url=detail_url, body=html.encode("utf-8"), encoding="utf-8"
        )
        self.parse_detail(detail_response)

    def parse_detail(self, response):
        project_name = "Demo Project"
        publish_date = "2024-01-01"
        announcement_type = "公告"
        source_url = response.url
        fingerprint = generate_fingerprint(
            self.site_id, project_name, publish_date, announcement_type, source_url
        )
        if is_duplicate(self.site_id, fingerprint):
            return
        snapshot_url = save_html_snapshot(self.site_id, fingerprint, response.text)
        record = {
            "id": fingerprint,
            "site_id": self.site_id,
            "announcement_type": announcement_type,
            "project_name": project_name,
            "publish_date": publish_date,
            "fingerprint": fingerprint,
            "parser_version": self.parser_version,
            "create_time": "2024-01-01T00:00:00Z",
            "html_snapshot_url": snapshot_url,
            "source_url": source_url,
        }
        write_announcement(record)

