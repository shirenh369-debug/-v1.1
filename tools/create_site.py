import argparse
import os


def title_case(s: str) -> str:
    return "".join(x.capitalize() for x in s.replace("-", "_").split("_") if x)


def create_spider(site_id: str, name: str) -> str:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    tpl_path = os.path.join(root, "crawler", "spiders", "_template_spider.py")
    out_path = os.path.join(root, "crawler", "spiders", f"{site_id}_spider.py")
    with open(tpl_path, "r", encoding="utf-8") as f:
        tpl = f.read()
    cls = f"{title_case(site_id)}Spider"
    tpl = tpl.replace("class TemplateSpider(BaseEpointSpider):", f"class {cls}(BaseEpointSpider):")
    tpl = tpl.replace('site_id = "CHANGE_ME"', f'site_id = "{site_id}"')
    lines = tpl.splitlines(True)
    for i, ln in enumerate(lines):
        if ln.startswith(f"class {cls}(BaseEpointSpider):"):
            lines.insert(i + 1, f'    name = "{name}"\n')
            break
    final = "".join(lines)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(final)
    return out_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site_id", required=True)
    ap.add_argument("--name", required=True)
    args = ap.parse_args()
    out_path = create_spider(args.site_id, args.name)
    print(f"✅ Spider created: {out_path}")
    cfg = f'''
Add this to SITES_CONFIG in tools/push_seeds.py:

SITES_CONFIG["{args.site_id}"] = {{
    "api_url": "https://example.com/EpointWebBuilder/rest/frontAppCustomAction/getPageInfoListNewYzm",
    "categories": ["002001", "002002"],
    "page_size": 10,
    "method": "POST",
    "body_format": "form",
    "headers": {{
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://example.com",
        "Referer": "https://example.com/",
        "X-Requested-With": "XMLHttpRequest",
    }},
    "verify": False,
    "count_path": ["custom", "count"],
    "default_max_pages": 1000,
}}
'''
    print(cfg.strip())


if __name__ == "__main__":
    main()
