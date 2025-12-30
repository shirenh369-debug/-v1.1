import json
import redis
import requests
from parsel import Selector
from datetime import datetime


def get_cookie():
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    return r.get("cookies:yancheng") or ""


def parse_detail(html, url):
    sel = Selector(html or "")
    kv = {}
    for row in sel.xpath("//table//tr"):
        tds = row.xpath("td|th")
        if len(tds) >= 2:
            k = (tds[0].xpath("string(.)").get() or "").strip()
            v = (tds[1].xpath("string(.)").get() or "").strip()
            if k:
                kv[k] = v
    def g(keys):
        for k in keys:
            v = kv.get(k)
            if v:
                return v
        return ""
    bid = {
        "type": "bid_result",
        "id": "yancheng|" + url,
        "url": url,
        "create_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
        "province": "江苏省",
        "city": "盐城市",
        "district": "",
        "project_no": g(["项目编号", "招标编号", "标段编号"]),
        "project_name": g(["项目名称", "招标项目名称"]),
        "section_no": g(["标段编号"]),
        "section_name": g(["标段名称"]),
        "tenderer_name": g(["建设单位", "招标人"]),
        "winner_name": g(["中标单位", "中标候选人第一名", "中标人"]),
        "winning_amount": g(["中标价格", "中标价", "中标金额"]),
        "project_manager": g(["项目经理", "项目负责人"]),
        "project_manager_cert": g(["项目经理证书编号", "注册证书编号"]),
        "contract_period": g(["合同工期", "工期"]),
        "quality_requirements": g(["质量要求", "质量标准"]),
        "project_location": g(["项目地点", "建设地点"]),
        "public_time": g(["公示时间", "公告时间", "发布时间"]),
        "ext_json": json.dumps(kv, ensure_ascii=False),
    }
    return bid


def stream_load(record):
    url = "http://192.168.3.72:8030/api/crawler_dev/bid_results/_stream_load"
    payload = json.dumps(record, ensure_ascii=False) + "\n"
    headers = {
        "label": "ggzy-manual-load",
        "format": "json",
        "read_json_by_line": "true",
        "strict_mode": "true",
        "Expect": "100-continue",
    }
    r = requests.put(url, data=payload.encode("utf-8"), headers=headers, auth=("root", "zjsj123"), allow_redirects=False, timeout=30)
    if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("Location"):
        loc = r.headers["Location"]
        r = requests.put(loc, data=payload.encode("utf-8"), headers=headers, auth=("root", "zjsj123"), allow_redirects=False, timeout=30)
    print(f"stream load status={r.status_code} body={r.text[:200]}")
    return r.status_code >= 200 and r.status_code < 300


def main():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json;charset=UTF-8",
        "Origin": "https://ycggzy.jszwfw.gov.cn",
        "Referer": "https://ycggzy.jszwfw.gov.cn/",
        "X-Requested-With": "XMLHttpRequest",
    }
    cookie = get_cookie()
    if cookie:
        headers["Cookie"] = cookie
    api = "https://ycggzy.jszwfw.gov.cn/cums/home/notice/noticePage"
    body = {"size": 1, "current": 1, "classCode": "transactionInfo-1", "minTag": "-1", "keyword": ""}
    resp = requests.post(api, json=body, headers=headers, timeout=20)
    data = resp.json()
    recs = (((data or {}).get("data") or {}).get("records") or [])
    if not recs:
        print("{}")
        return
    iid = recs[0].get("id")
    if not iid:
        print("{}")
        return
    detail_url = "https://ycggzy.jszwfw.gov.cn/detail?id=" + str(iid)
    html = requests.get(detail_url, headers={"User-Agent": headers["User-Agent"], "Cookie": cookie}, timeout=20).text
    bid = parse_detail(html, detail_url)
    ok = stream_load(bid)
    if ok:
        print(json.dumps({"project_name": bid["project_name"], "winner_name": bid["winner_name"], "winning_amount": bid["winning_amount"], "project_manager": bid["project_manager"]}, ensure_ascii=False))
    else:
        print("{}")


if __name__ == "__main__":
    main()
