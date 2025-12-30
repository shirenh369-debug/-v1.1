import os
import sys
import json
import re
import redis
import requests
from playwright.sync_api import sync_playwright
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from crawler.parsers.engine import UniversalRuleParser


def parse_cookie_pairs(cookie_str):
    pairs = []
    for part in (cookie_str or "").split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        name, value = part.split("=", 1)
        pairs.append({"name": name.strip(), "value": value.strip(), "domain": "ycggzy.jszwfw.gov.cn", "path": "/"})
    return pairs


def winning_to_number(s):
    if s is None:
        return None
    txt = str(s)
    txt = txt.replace(",", "")
    m = re.search(r"([0-9]+(?:\.[0-9]+)?)", txt)
    if m:
        try:
            return float(m.group(1))
        except Exception:
            return None
    return None


def stream_load(record):
    url = "http://192.168.3.72:8030/api/crawler_dev/bid_results/_stream_load"
    headers = {
        "label": "ggzy-yc-real",
        "format": "json",
        "read_json_by_line": "true",
        "strict_mode": "true",
        "Expect": "100-continue",
    }
    payload = json.dumps(record, ensure_ascii=False) + "\n"
    r = requests.put(url, data=payload.encode("utf-8"), headers=headers, auth=("root", "zjsj123"), allow_redirects=False, timeout=30)
    if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
        loc = r.headers["Location"]
        r = requests.put(loc, data=payload.encode("utf-8"), headers=headers, auth=("root", "zjsj123"), allow_redirects=False, timeout=30)
    print(f"[stream] status={r.status_code} body={r.text[:200]}")
    return 200 <= r.status_code < 300


def main():
    detail_url = "https://ycggzy.jszwfw.gov.cn/detail?id=91915&code=2c9ea8ad9aca0757019ae870ff696e78&title=%E4%BA%A4%E6%98%93%E4%BF%A1%E6%81%AF&type=1&subTitle=%E5%B7%A5%E7%A8%8B%E5%BB%BA%E8%AE%BE"
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    cookie_str = r.get("cookies:yancheng") or ""
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "rules"))
    engine = UniversalRuleParser(root)
    rules = engine.load("yancheng", "bid_result")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        cookies = parse_cookie_pairs(cookie_str)
        if cookies:
            context.add_cookies(cookies)
        page = context.new_page()
        page.goto(detail_url)
        page.wait_for_load_state("networkidle")
        iframe = page.locator("iframe").first
        src = iframe.get_attribute("src")
        inner_html = ""
        if src:
            fp = context.new_page()
            fp.goto(src)
            fp.wait_for_load_state("networkidle")
            inner_html = fp.content()
        else:
            inner_html = page.content()
        browser.close()
    out = engine.extract(inner_html, rules)
    rec = {
        "id": "yancheng|" + detail_url,
        "site_id": "yancheng",
        "url": detail_url,
        "title": "",
        "publish_date": "",
        "create_time": "",
        "sub_type": "win_notice",
        "industry": "Construction",
        "location": "江苏省盐城市",
        "source_seed": "{}",
        "winner_name": out.get("winner_name") or "",
        "winning_amount": out.get("winning_amount") or "",
        "project_manager": out.get("project_manager") or "",
        "project_manager_cert": "",
        "contract_period": "",
        "quality_requirements": "",
        "project_location": "",
        "project_name": out.get("project_name") or "",
        "project_no": out.get("project_no") or "",
    }
    ok = stream_load(rec)
    if ok:
        print(json.dumps({"project_name": rec["project_name"], "winner_name": rec["winner_name"], "winning_amount": winning_to_number(rec["winning_amount"])}, ensure_ascii=False))
    else:
        print("{}")


if __name__ == "__main__":
    main()
