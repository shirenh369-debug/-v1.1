import os
import sys
from scrapy.crawler import CrawlerProcess
from scrapy.utils.log import configure_logging
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from crawler.spiders.jiangsu_spider import JiangsuSpider
import collections
import collections.abc
if not hasattr(collections, 'Iterable'):
    collections.Iterable = collections.abc.Iterable
# --- Patch for Scrapy 2.13+ vs Scrapy-Redis (Fixing 'reqser' error) ---
import types
from scrapy.utils import python
from scrapy.utils import request as request_utils
if 'scrapy.utils.reqser' not in sys.modules:
    reqser = types.ModuleType('scrapy.utils.reqser')
    def request_to_dict(request, spider=None):
        return request.to_dict(spider=spider)
    reqser.request_to_dict = request_to_dict
    def request_from_dict(d, spider=None):
        try:
            return request_utils.request_from_dict(d, spider=spider)
        except TypeError:
            return request_utils.request_from_dict(d)
    reqser.request_from_dict = request_from_dict
    sys.modules['scrapy.utils.reqser'] = reqser
# Patch request_fingerprint if missing (Scrapy 2.13+ compatibility)
import hashlib
try:
    _ = request_utils.request_fingerprint
except AttributeError:
    from w3lib.url import canonicalize_url
    def request_fingerprint(request, include_headers=None):
        fp = hashlib.sha1()
        fp.update(request.method.encode('utf-8'))
        fp.update(canonicalize_url(request.url).encode('utf-8'))
        body = request.body or b""
        fp.update(body)
        return fp.hexdigest()
    request_utils.request_fingerprint = request_fingerprint


def main():
    settings = {
        "LOG_LEVEL": "INFO",
        "DOWNLOADER_CLIENTCONTEXTFACTORY": "crawler.tls.context.ScrambledTLSContextFactory",
        "DOWNLOADER_MIDDLEWARES": {"crawler.middlewares.rotate_ua.RotateUserAgentMiddleware": 400},
        "ITEM_PIPELINES": {"crawler.pipelines.doris_pipeline.DorisPipeline": 300},
        "DORIS_HOST": "http://192.168.3.72:8030",
        "DORIS_DB": "crawler_dev",
        "DORIS_TABLE": "unified_announcements",
        "DORIS_USER": "root",
        "DORIS_PASS": "zjsj123",
        "DORIS_PIPELINE_BUFFER": 10,
        "DUPEFILTER_CLASS": "scrapy_redis_bloomfilter.dupefilter.RFPDupeFilter",
        "BLOOMFILTER_HASH_NUMBER": 6,
        "BLOOMFILTER_BIT": 30,
        "SCHEDULER": "scrapy_redis.scheduler.Scheduler",
        "SCHEDULER_PERSIST": True,
        "SCHEDULER_QUEUE_CLASS": "scrapy_redis.queue.SpiderPriorityQueue",
        "REDIS_URL": "redis://192.168.3.73:6379",
    }
    configure_logging(settings)
    process = CrawlerProcess(settings=settings)
    process.crawl(JiangsuSpider)
    process.start()


if __name__ == "__main__":
    main()
