import json
import requests
from datetime import datetime


def main():
    rec = {
        "id": "yancheng|https://ycggzy.jszwfw.gov.cn/detail?id=test123",
        "site_id": "yancheng",
        "url": "https://ycggzy.jszwfw.gov.cn/detail?id=test123",
        "title": "测试中标公告（验证管道）",
        "publish_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "create_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "sub_type": "win_notice",
        "industry": "Construction",
        "location": "江苏省盐城市",
        "source_seed": "{}",
        "winner_name": "盐城测试中标单位",
        "winning_amount": "1000000",
        "project_manager": "张三",
        "project_manager_cert": "",
        "contract_period": "",
        "quality_requirements": "",
        "project_location": "盐城市",
    }
    url = "http://192.168.3.72:8030/api/crawler_dev/bid_results/_stream_load"
    headers = {
        "label": "ggzy-test-insert",
        "format": "json",
        "read_json_by_line": "true",
        "strict_mode": "true",
        "Expect": "100-continue",
    }
    payload = json.dumps(rec, ensure_ascii=False) + "\n"
    r = requests.put(url, data=payload.encode("utf-8"), headers=headers, auth=("root", "zjsj123"), allow_redirects=False, timeout=30)
    if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
        loc = r.headers["Location"]
        r = requests.put(loc, data=payload.encode("utf-8"), headers=headers, auth=("root", "zjsj123"), allow_redirects=False, timeout=30)
    print(f"status={r.status_code} body={r.text[:200]}")


if __name__ == "__main__":
    main()
