import json
import time
import requests

URL = "http://jsggzy.jszwfw.gov.cn/inteligentsearch/rest/esinteligentsearch/getFullTextDataNew"
HEADERS = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (Probe; Epoint ES)"}


def probe_cnum(cnum: str):
    payload = {
        "token": "",
        "pn": 1,
        "rn": 10,
        "wd": "",
        "cnum": cnum,
        "sort": "date",
        "ssort": "desc",
        "cl": 200,
        "condition": [],
    }
    print(f"\n=== Probing cnum={cnum} ===")
    try:
        resp = requests.post(URL, headers=HEADERS, data=json.dumps(payload), timeout=10)
        print(f"HTTP Status: {resp.status_code}")
        print(resp.text[:500])
    except Exception as e:
        print(repr(e))


if __name__ == "__main__":
    targets = ["001", "002", "012", "013"]
    for t in targets:
        probe_cnum(t)
        time.sleep(1)
