import json
import redis
from playwright.sync_api import sync_playwright


def main():
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        page.goto("http://jsggzy.jszwfw.gov.cn/")
        page.wait_for_load_state("networkidle")
        cookies = context.cookies()
        pairs = []
        for c in cookies:
            name = c.get("name")
            value = c.get("value")
            if not name or value is None:
                continue
            pairs.append(f"{name}={value}")
        cookie_str = "; ".join(pairs)
        r.set("cookies:jiangsu", cookie_str)
        page.goto("https://ycggzy.jszwfw.gov.cn/")
        page.wait_for_load_state("networkidle")
        cookies = context.cookies()
        pairs = []
        for c in cookies:
            name = c.get("name")
            value = c.get("value")
            if not name or value is None:
                continue
            pairs.append(f"{name}={value}")
        cookie_str = "; ".join(pairs)
        r.set("cookies:yancheng", cookie_str)
        browser.close()
    print("Cookies refreshed for Jiangsu")
    print("Cookies refreshed for Yancheng")


if __name__ == "__main__":
    main()
