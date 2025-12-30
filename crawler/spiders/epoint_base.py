import collections
import collections.abc
# Monkey patch for Python 3.10+ compatibility
if not hasattr(collections, 'Iterable'):
    collections.Iterable = collections.abc.Iterable
import os
import json
import urllib.parse
import redis
from scrapy_redis.spiders import RedisSpider
from scrapy.http import Request, FormRequest
from crawler.parsers.engine import UniversalRuleParser
from crawler.items import BidResultItem, TenderNoticeItem, ChangeNoticeItem, PlanNoticeItem, CandidateNoticeItem

class BaseEpointSpider(RedisSpider):
    site_id: str = ""
    redis_key: str | None = None
    rules_root: str | None = None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.redis_key and self.site_id:
            self.redis_key = f"{self.site_id}:start_urls"
        self.rules_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "rules"))
        self._engine = UniversalRuleParser(self.rules_root)
    
    def detect_sub_type(self, title: str, category: str | None = None, industry: str | None = None) -> str:
        if not title:
            return "unknown"
        t = str(title).lower()
        if industry == "Procurement":
            if ("公告" in t) and not (("中标" in t) or ("成交" in t) or ("结果" in t)):
                return "tender_notice"
        if ("中标" in t) or ("成交" in t) or ("结果" in t):
            return "win_notice"
        if ("招标" in t) or ("采购" in t) or ("谈判" in t) or ("磋商" in t):
            return "tender_notice"
        if ("变更" in t) or ("更正" in t) or ("澄清" in t):
            return "change_notice"
        return "unknown"

    def map_sub_type(self, sub_type: str) -> str:
        if sub_type in ("win_notice", "bid_result"):
            return "bid_result"
        if sub_type == "tender_notice":
            return "tender_notice"
        if sub_type == "change_notice":
            return "change_notice"
        if sub_type == "plan_notice":
            return "plan_notice"
        if sub_type == "candidate_notice":
            return "candidate_notice"
        if sub_type == "contract_notice":
            return "contract_notice"
        return "unknown"

    def parse_detail(self, response):
        base = response.meta.get("base") or {}
        sub = str(base.get("sub_type") or "")
        notice_type = self.map_sub_type(sub)
        if notice_type == "unknown":
            return
        rules = self._engine.load(self.site_id, notice_type)
        extracted = self._engine.extract(response.text or "", rules)
        item_type = str(rules.get("model") or "")
        common = {
            "id": base.get("id") or "",
            "site_id": self.site_id,
            "url": response.url,
            "title": base.get("title") or "",
            "publish_date": base.get("publish_date") or "",
            "create_time": base.get("create_time") or "",
            "sub_type": base.get("sub_type") or "",
            "industry": base.get("industry") or "",
            "location": base.get("location") or "",
            "source_seed": base.get("source_seed") or "",
        }
        if item_type == "BidResultItem":
            item = BidResultItem(**common, **extracted).to_dict()
            item["type"] = "bid_result"
            yield item
        elif item_type == "TenderNoticeItem":
            item = TenderNoticeItem(**common, **extracted).to_dict()
            item["type"] = "tender_notice"
            yield item
        elif item_type == "ChangeNoticeItem":
            item = ChangeNoticeItem(**common, **extracted).to_dict()
            item["type"] = "change_notice"
            yield item
        elif item_type == "PlanNoticeItem":
            item = PlanNoticeItem(**common, **extracted).to_dict()
            item["type"] = "plan_notice"
            yield item
        elif item_type == "CandidateNoticeItem":
            item = CandidateNoticeItem(**common, **extracted).to_dict()
            item["type"] = "candidate_notice"
            yield item

    def get_site_cookie(self) -> str | None:
        try:
            url = self.crawler.settings.get("REDIS_URL") or ""
            host = "127.0.0.1"
            port = 6379
            db = 0
            if url.startswith("redis://"):
                v = url[len("redis://"):]
                parts = v.split("/")
                hp = parts[0]
                if ":" in hp:
                    host, p = hp.split(":", 1)
                    port = int(p)
                else:
                    host = hp
                if len(parts) > 1 and parts[1]:
                    try:
                        db = int(parts[1])
                    except Exception:
                        pass
            r = redis.StrictRedis(host=host, port=port, db=db, decode_responses=True)
            return r.get(f"cookies:{self.site_id}") or None
        except Exception:
            return None

    def make_request_from_data(self, data):
        s = data.decode("utf-8") if isinstance(data, (bytes, bytearray)) else data
        payload = json.loads(s)
        url = payload.get("url")
        method = str(payload.get("method") or "POST").upper()
        body_params = payload.get("data") or {}
        meta = payload.get("meta") or {}
        meta = dict(meta)
        meta.setdefault("seed", payload)
        headers = payload.get("headers") or meta.get("headers") or {}
        cookie = meta.get("cookie")
        if cookie and "Cookie" not in headers:
            headers["Cookie"] = cookie
        if "Cookie" not in headers:
            auto_cookie = self.get_site_cookie()
            if auto_cookie:
                headers["Cookie"] = auto_cookie
        body_format = payload.get("body_format") or meta.get("body_format") or None
        if method == "POST":
            if (
                body_format == "json"
                or str(headers.get("Content-Type") or "").lower().startswith("application/json")
                or ("esinteligentsearch" in str(url))
            ):
                if "Content-Type" not in headers:
                    headers["Content-Type"] = "application/json;charset=UTF-8"
                return Request(url=url, method="POST", headers=headers, body=json.dumps(body_params), meta=meta, callback=self.parse, dont_filter=True)
            return FormRequest(url=url, formdata=body_params, headers=headers, meta=meta, callback=self.parse, dont_filter=True)
        if isinstance(body_params, dict) and body_params:
            qs = urllib.parse.urlencode(body_params, doseq=True)
            sep = "&" if urllib.parse.urlparse(url).query else "?"
            url = f"{url}{sep}{qs}"
        return Request(url=url, method="GET", headers=headers, meta=meta, callback=self.parse, dont_filter=True)
