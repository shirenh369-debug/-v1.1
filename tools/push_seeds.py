import collections
import collections.abc
# Monkey patch for Python 3.10+ compatibility
if not hasattr(collections, 'Iterable'):
    collections.Iterable = collections.abc.Iterable
import json
import math
import time
import requests
import redis
import subprocess
import ssl
import urllib3
from requests.adapters import HTTPAdapter


class SSLAdapter(HTTPAdapter):
    def __init__(self, ssl_context: ssl.SSLContext, **kwargs):
        self._ssl_context = ssl_context
        super().__init__(**kwargs)

    def init_poolmanager(self, connections, maxsize, block=False):
        self.poolmanager = urllib3.PoolManager(num_pools=connections, maxsize=maxsize, block=block, ssl_context=self._ssl_context)

    def proxy_manager_for(self, proxy, **proxy_kwargs):
        proxy_kwargs["ssl_context"] = self._ssl_context
        return super().proxy_manager_for(proxy, **proxy_kwargs)


def _build_legacy_ctx():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        ctx.minimum_version = ssl.TLSVersion.TLSv1
        ctx.maximum_version = ssl.TLSVersion.TLSv1_2
    except Exception:
        pass
    try:
        ctx.set_ciphers("ALL:@SECLEVEL=0")
    except Exception:
        pass
    return ctx

SITES_CONFIG = {
    "henan": {
        "api_url": "https://hnsggzyjy.henan.gov.cn/EpointWebBuilder/rest/frontAppCustomAction/getPageInfoListNewYzm",
        "categories": ["002001", "002002", "002003", "002004"],
        "page_size": 10,
        "default_max_pages": 1000,
        "method": "POST",
        "body_format": "form",
        "headers": {
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": "https://hnsggzyjy.henan.gov.cn",
            "Referer": "https://hnsggzyjy.henan.gov.cn/",
            "X-Requested-With": "XMLHttpRequest",
        },
        "verify": False,
        "count_path": ["custom", "count"],
    }
}

def build_jiangsu_payload(cat: str, page: int, page_size: int) -> dict:
    return {
        "token": "",
        "pn": page,
        "rn": page_size,
        "wd": "",
        "cnum": "001",
        "sort": "{\"infodatepx\":\"0\"}",
        "ssort": "title",
        "cl": 200,
        "condition": [
            {"fieldName": "categorynum", "equal": cat, "isLike": True, "likeType": 2},
            {"fieldName": "infodate", "greater": "2024-01-01", "less": "2024-12-31"},
        ],
    }

SITES_CONFIG["jiangsu"] = {
    "api_url": "http://jsggzy.jszwfw.gov.cn/inteligentsearch/rest/esinteligentsearch/getFullTextDataNew",
    "categories": ["003001", "003002"],
    "page_size": 10,
    "page_start": 0,
    "method": "POST",
    "body_format": "json",
    "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "http://jsggzy.jszwfw.gov.cn/jyxx/tradeInfonew.html",
        "Accept": "application/json",
        "Content-Type": "application/json;charset=UTF-8",
        "Host": "jsggzy.jszwfw.gov.cn",
        "Origin": "http://jsggzy.jszwfw.gov.cn",
        "X-Requested-With": "XMLHttpRequest",
    },
    "verify": True,
    "count_path": ["result", "totalcount"],
    "payload_builder": build_jiangsu_payload,
}

def build_yancheng_payload(cat_cfg: dict, page: int, page_size: int) -> dict:
    body = {
        "size": page_size,
        "current": page,
        "classCode": cat_cfg.get("code"),
        "minTag": str(cat_cfg.get("tag", "-1")),
        "keyword": "",
    }
    extra = cat_cfg.get("extra") or {}
    if isinstance(extra, dict):
        body.update(extra)
    return body

SITES_CONFIG["yancheng"] = {
    "api_url": "https://ycggzy.jszwfw.gov.cn/cums/home/notice/noticePage",
    "categories": [
        {"code": "transactionInfo-1", "tag": "1", "sub_type": "tender_notice", "extra": {"type": "transactionInfo"}},
        {"code": "transactionInfo-1", "tag": "4", "sub_type": "bid_result", "extra": {}},
        {"code": "transactionInfo-1", "tag": "0", "sub_type": "plan_notice", "extra": {"type": "transactionInfo"}},
        {"code": "transactionInfo-1", "tag": "3", "sub_type": "candidate_notice", "extra": {"type": "transactionInfo"}},
        {"code": "transactionInfo-1", "tag": "5", "sub_type": "contract_notice", "extra": {"type": "transactionInfo"}},
    ],
    "page_size": 8,
    "page_start": 1,
    "default_max_pages": 1000,
    "method": "POST",
    "body_format": "json",
    "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json;charset=UTF-8",
        "Origin": "https://ycggzy.jszwfw.gov.cn",
        "Referer": "https://ycggzy.jszwfw.gov.cn/",
        "X-Requested-With": "XMLHttpRequest",
    },
    "verify": True,
    "count_path": ["data", "total"],
    "payload_builder": build_yancheng_payload,
}


def get_by_path(obj, path):
    cur = obj
    for key in path:
        if not isinstance(cur, dict):
            return None
        cur = cur.get(key)
    return cur


def fetch_count(site_id: str, cat_code, retries: int = 3, timeout: int = 20) -> int:
    cfg = SITES_CONFIG[site_id]
    if cfg.get("payload_builder"):
        if site_id == "yancheng" and isinstance(cat_code, dict):
            body = cfg["payload_builder"](cat_code, cfg.get("page_start", 1), cfg["page_size"])
        else:
            body = cfg["payload_builder"](cat_code, cfg.get("page_start", 1), cfg["page_size"])
    else:
        body = {"categoryNum": cat_code, "pageIndex": 1, "pageSize": cfg["page_size"]}
    for i in range(retries):
        try:
            headers = dict(cfg.get("headers") or {})
            if "Cookie" not in headers:
                r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
                cookie = r.get(f"cookies:{site_id}")
                if cookie:
                    headers["Cookie"] = cookie
            if site_id == "henan":
                s = requests.Session()
                s.mount("https://", SSLAdapter(_build_legacy_ctx()))
                if cfg["method"].upper() == "POST":
                    if cfg["body_format"] == "json":
                        resp = s.post(cfg["api_url"], json=body, headers=headers, timeout=timeout)
                    else:
                        resp = s.post(cfg["api_url"], data=body, headers=headers, timeout=timeout)
                else:
                    resp = s.get(cfg["api_url"], params=body, headers=headers, timeout=timeout)
            else:
                if cfg["method"].upper() == "POST":
                    if cfg["body_format"] == "json":
                        resp = requests.post(
                            cfg["api_url"],
                            json=body,
                            headers=headers,
                            timeout=timeout,
                            verify=cfg.get("verify", True),
                        )
                    else:
                        resp = requests.post(
                            cfg["api_url"],
                            data=body,
                            headers=headers,
                            timeout=timeout,
                            verify=cfg.get("verify", True),
                        )
                else:
                    resp = requests.get(
                        cfg["api_url"],
                        params=body,
                        headers=headers,
                        timeout=timeout,
                        verify=cfg.get("verify", True),
                    )
            data = resp.json()
            count = get_by_path(data, cfg["count_path"])
            if not isinstance(count, int):
                for p in (
                    ["custom", "count"],
                    ["custom", "totalcount"],
                    ["custom", "pageCount"],
                    ["pageInfo", "count"],
                    ["pageInfo", "total"],
                    ["result", "total"],
                    ["total"],
                    ["count"],
                ):
                    v = get_by_path(data, p)
                    if isinstance(v, int):
                        count = v
                        break
            if not isinstance(count, int):
                items = None
                c = data.get("custom") if isinstance(data, dict) else None
                if isinstance(c, dict):
                    items = c.get("infodata")
                if not isinstance(items, list):
                    for k in ("pageInfoList", "list", "rows", "datas", "data"):
                        it = data.get(k)
                        if isinstance(it, list):
                            items = it
                            break
                if isinstance(items, list):
                    count = len(items)
            if isinstance(count, int):
                return count
        except Exception:
            if site_id == "henan":
                try:
                    payload = f"categoryNum={cat_code}&pageIndex=1&pageSize={cfg['page_size']}"
                    out = subprocess.check_output(
                        [
                            "curl",
                            "-s",
                            "-k",
                            "-X",
                            "POST",
                            cfg["api_url"],
                            "--data",
                            payload,
                            "-H",
                            "Content-Type: application/x-www-form-urlencoded; charset=UTF-8",
                            "-H",
                            "Accept: application/json",
                            "-H",
                            "User-Agent: Mozilla/5.0",
                            "-H",
                            f"Origin: https://hnsggzyjy.henan.gov.cn",
                            "-H",
                            f"Referer: https://hnsggzyjy.henan.gov.cn/",
                        ],
                        timeout=timeout,
                    )
                    text = out.decode("utf-8", errors="ignore")
                    data = json.loads(text)
                    count = get_by_path(data, cfg["count_path"]) or get_by_path(data, ["custom", "count"])
                    if isinstance(count, int):
                        return count
                except Exception:
                    pass
        time.sleep(1)
    return 0


def main():
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    total_pushed = 0
    for site_id, cfg in SITES_CONFIG.items():
        list_key = f"{site_id}:start_urls"
        dedup_key = f"{site_id}:dedup_seeds"
        for cat in cfg["categories"]:
            total_count = fetch_count(site_id, cat)
            if total_count > 0:
                max_page = math.ceil(total_count / cfg["page_size"])
            elif "default_max_pages" in cfg:
                print(f"⚠️ Count fetch failed for {cat}. Using default limit: {cfg['default_max_pages']}")
                max_page = cfg["default_max_pages"]
            else:
                max_page = 0
            print(f"Category {cat} has {total_count} items, {max_page} pages.")
            start = cfg.get("page_start", 1)
            end = start + max_page
            for page in range(start, end):
                seed_id = f"{site_id}:{cat}:{page}"
                if r.sismember(dedup_key, seed_id):
                    continue
                if cfg.get("payload_builder"):
                    body = cfg["payload_builder"](cat, page, cfg["page_size"])
                else:
                    body = {"categoryNum": cat, "pageIndex": page, "pageSize": cfg["page_size"]}
                payload = {
                    "url": cfg["api_url"],
                    "method": cfg["method"],
                    "body_format": cfg.get("body_format"),
                    "headers": cfg.get("headers"),
                    "data": body,
                    "meta": {"site": site_id, "category": cat, "page": page, "sub_type": (cat.get("sub_type") if isinstance(cat, dict) else None)},
                }
                r.lpush(list_key, json.dumps(payload, ensure_ascii=False))
                r.sadd(dedup_key, seed_id)
                total_pushed += 1
    print(f"Done. Pushed {total_pushed} seeds.")


if __name__ == "__main__":
    main()
