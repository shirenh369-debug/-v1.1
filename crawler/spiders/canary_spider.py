import scrapy
from crawler.spiders.base_spider import BaseSpider


class CanarySpider(BaseSpider):
    name = "canary_probe_v1"
    site_id = "canary_probe_v1"
    custom_settings = {
        "DOWNLOAD_DELAY": 2,
        "RANDOMIZE_DOWNLOAD_DELAY": False,
        "CONCURRENT_REQUESTS": 1,
        "RETRY_TIMES": 1,
        "CLOSESPIDER_PAGECOUNT": 5,
    }

    def start_requests(self):
        self._wait_for_rate_limit()
        yield scrapy.Request(
            url="http://httpbin.org/ip",
            callback=self.parse,
            meta={"proxy_level": "datacenter"},
        )

    def parse(self, response):
        self.logger.info(response.text)
