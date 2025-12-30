import json
import math
import redis
from push_seeds import SITES_CONFIG, build_yancheng_payload


def main():
    cfg = SITES_CONFIG["yancheng"]
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    list_key = "yancheng:start_urls"
    dedup_key = "yancheng:dedup_seeds"
    cat = "transactionInfo-1"
    max_page = int(cfg.get("default_max_pages", 100))
    start = cfg.get("page_start", 1)
    end = start + max_page
    total_pushed = 0
    for page in range(start, end):
        seed_id = f"yancheng:{cat}:{page}"
        if r.sismember(dedup_key, seed_id):
            continue
        body = build_yancheng_payload(cat, page, cfg["page_size"])
        payload = {
            "url": cfg["api_url"],
            "method": cfg["method"],
            "body_format": cfg.get("body_format"),
            "headers": cfg.get("headers"),
            "data": body,
            "meta": {"site": "yancheng", "category": cat, "page": page},
        }
        r.lpush(list_key, json.dumps(payload, ensure_ascii=False))
        r.sadd(dedup_key, seed_id)
        total_pushed += 1
    print(f"Pushed yancheng seeds: {total_pushed}")


if __name__ == "__main__":
    main()
