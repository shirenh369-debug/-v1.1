import argparse
import sys
from pathlib import Path
from datetime import date
import re


def _validate_site_id(site_id: str) -> bool:
    return bool(re.fullmatch(r"[a-z]+(?:_[a-z]+)*", site_id))


def _class_name_from_site_id(site_id: str) -> str:
    parts = site_id.split("_")
    return "".join(p.capitalize() for p in parts) + "Spider"


def _template(site_id: str, domain: str, generated_date: str) -> str:
    class_name = _class_name_from_site_id(site_id)
    return f'''"""
Auto-generated Spider

site_id: {site_id}
domain: {domain}
generated_at: {generated_date}
"""

from crawler.spiders.base_spider import BaseSpider


class {class_name}(BaseSpider):
    name = "{site_id}"
    site_id = "{site_id}"
    parser_version = "v1"

    start_urls = []

    def parse_list(self, response):
        """
        TODO:
        - 解析列表页
        - 提取详情页 URL
        """
        pass

    def parse_detail(self, response):
        """
        TODO:
        - 解析详情页
        - 构造 raw_data
        - 串联主链路
        """
        pass
'''


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Create a compliant spider scaffold")
    parser.add_argument("--site_id", required=True, help="snake_case site id, e.g., city_xx")
    parser.add_argument("--domain", required=True, help="domain for comment, e.g., xx.gov.cn")
    args = parser.parse_args(argv)

    site_id = args.site_id
    domain = args.domain

    if not isinstance(site_id, str) or not _validate_site_id(site_id):
        print("Error: site_id must be snake_case (e.g., city_xx)")
        return 1
    if not isinstance(domain, str) or domain.strip() == "":
        print("Error: domain is required")
        return 1

    base_dir = Path(__file__).resolve().parents[1]
    target = base_dir / "spiders" / f"{site_id}_spider.py"

    if target.exists():
        print(f"Spider already exists: {target.as_posix()}")
        return 0

    content = _template(site_id, domain, date.today().isoformat())
    target.write_text(content, encoding="utf-8")
    print(f"Spider created: {target.as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

