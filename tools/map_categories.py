import subprocess
import re
import json


def fetch(url: str) -> str:
    try:
        out = subprocess.check_output(["curl", "-s", "-k", url], timeout=25)
        return out.decode("utf-8", errors="ignore")
    except Exception:
        return ""


def extract_categories(html: str) -> dict:
    codes = {}
    for m in re.finditer(r"category[Nn]um=([0-9]{3,})", html):
        code = m.group(1)
        codes.setdefault(code, 0)
        codes[code] += 1
    for m in re.finditer(r"/[A-Za-z]+/([0-9]{3,})/", html):
        code = m.group(1)
        codes.setdefault(code, 0)
        codes[code] += 1
    return codes


def main():
    url = "https://hnsggzyjy.henan.gov.cn/"
    html = fetch(url)
    cats = extract_categories(html)
    if not cats:
        api = "https://hnsggzyjy.henan.gov.cn/EpointWebBuilder/rest/frontAppCustomAction/getPageInfoListNewYzm"
        payload = "categoryNum=001&pageIndex=1&pageSize=10"
        try:
            out = subprocess.check_output(["curl", "-s", "-k", "-X", "POST", api, "--data", payload], timeout=25)
            text = out.decode("utf-8", errors="ignore")
            data = json.loads(text)
            custom = data.get("custom") if isinstance(data, dict) else None
            items = custom.get("infodata") if isinstance(custom, dict) else None
            if isinstance(items, list):
                for it in items:
                    code = it.get("categorynum")
                    if isinstance(code, str) and code:
                        cats.setdefault(code, 0)
                        cats[code] += 1
        except Exception:
            pass
    print(json.dumps(cats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
