import os
import sys
import json
import redis
from playwright.sync_api import sync_playwright
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from crawler.parsers.engine import UniversalRuleParser


def get_cookie():
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    return r.get("cookies:yancheng") or ""


def parse_cookie_pairs(cookie_str):
    pairs = []
    for part in (cookie_str or "").split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            name, value = part.split("=", 1)
            pairs.append({"name": name.strip(), "value": value.strip(), "domain": "ycggzy.jszwfw.gov.cn", "path": "/"})
    return pairs


def main():
    url = "https://ycggzy.jszwfw.gov.cn/detail?id=91915&code=2c9ea8ad9aca0757019ae870ff696e78&title=%E4%BA%A4%E6%98%93%E4%BF%A1%E6%81%AF&type=1&subTitle=%E5%B7%A5%E7%A8%8B%E5%BB%BA%E8%AE%BE"
    dbg_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "debug_yancheng.html"))
    inner_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "debug_yancheng_iframe.html"))
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        cookie_str = get_cookie()
        cookies = parse_cookie_pairs(cookie_str)
        if cookies:
            context.add_cookies(cookies)
        page = context.new_page()
        page.goto(url)
        page.wait_for_load_state("networkidle")
        html = page.content()
        with open(dbg_path, "w", encoding="utf-8") as f:
            f.write(html or "")
        print(f"[debug] saved HTML: {dbg_path}")
        print(f"[debug] first 500 chars:\n{(html or '')[:500]}")
        # Extract iframe src
        iframe = page.locator("iframe").first
        src = iframe.get_attribute("src")
        print(f"[debug] iframe src: {src}")
        try:
            with open(os.path.abspath(os.path.join(os.path.dirname(__file__), "debug_yancheng_iframe_src.txt")), "w", encoding="utf-8") as f:
                f.write(src or "")
        except Exception:
            pass
        inner_html = ""
        if src:
            try:
                # Prefer navigating to iframe src directly to avoid cross-origin frame access issues
                frame_page = context.new_page()
                frame_page.goto(src)
                frame_page.wait_for_load_state("networkidle")
                inner_html = frame_page.content()
            except Exception:
                try:
                    inner_html = page.frame_locator("iframe").locator("body").inner_html()
                except Exception:
                    inner_html = ""
        with open(inner_path, "w", encoding="utf-8") as f:
            f.write(inner_html or "")
        print(f"[debug] saved iframe HTML: {inner_path}")
        print(f"[debug] iframe first 500 chars:\n{(inner_html or '')[:500]}")
        browser.close()
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "rules"))
    engine = UniversalRuleParser(root)
    rules = engine.load("yancheng", "bid_result")
    out = engine.extract(inner_html or html, rules)
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
