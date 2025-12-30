from playwright.sync_api import sync_playwright
from scrapy.http import HtmlResponse
import redis


def _parse_cookie_pairs(cookie_str: str):
    pairs = []
    for part in (cookie_str or "").split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        name, value = part.split("=", 1)
        pairs.append({"name": name.strip(), "value": value.strip(), "domain": "ycggzy.jszwfw.gov.cn", "path": "/"})
    return pairs


def _get_cookie(site_id: str):
    try:
        r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
        return r.get(f"cookies:{site_id}") or ""
    except Exception:
        return ""


class PlaywrightMiddleware:
    def process_request(self, request, spider):
        meta = getattr(request, "meta", {})
        if not meta.get("use_browser"):
            return None
        url = request.url
        cookie_str = meta.get("cookie") or _get_cookie(getattr(spider, "site_id", ""))
        print(f"[PlaywrightMiddleware] Rendering url: {url}")
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            cookies = _parse_cookie_pairs(cookie_str)
            if cookies:
                context.add_cookies(cookies)
            page = context.new_page()
            page.goto(url)
            page.wait_for_load_state("networkidle")
            inner_html = ""
            iframe = page.locator("iframe").first
            src = iframe.get_attribute("src")
            print(f"[PlaywrightMiddleware] iframe src: {src}")
            if src:
                try:
                    fp = context.new_page()
                    fp.goto(src)
                    fp.wait_for_load_state("networkidle")
                    inner_html = fp.content()
                except Exception:
                    inner_html = ""
            if not inner_html:
                try:
                    inner_html = page.content()
                except Exception:
                    inner_html = ""
            browser.close()
        print(f"[PlaywrightMiddleware] Done: {url} len={len(inner_html or '')}")
        return HtmlResponse(url=url, body=(inner_html or "").encode("utf-8"), encoding="utf-8", request=request)
