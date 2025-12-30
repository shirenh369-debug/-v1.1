import os
import sys
import json
import redis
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


def main():
    if len(sys.argv) < 2:
        print("Usage: python tools\\test_tender_rule.py <detail_url>")
        return
    detail_url = sys.argv[1]
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    cookie_str = r.get("cookies:yancheng") or ""
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "rules"))
    engine = UniversalRuleParser(root)
    rules = engine.load("yancheng", "tender_notice")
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
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
