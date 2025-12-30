import json
import uuid
import requests


def stream_load_once(
    fe_host: str = "http://192.168.3.72:8030",
    db: str = "ggzy",
    table: str = "announcements",
    user: str = "root",
    password: str = "zjsj123",
    row: dict | None = None,
) -> dict:
    row = row or {"id": "test-001", "title": "connection test"}
    url = f"{fe_host}/api/{db}/{table}/_stream_load"
    data = (json.dumps(row, ensure_ascii=False) + "\n").encode("utf-8")
    headers = {
        "label": f"ggzy-{uuid.uuid4().hex}",
        "format": "json",
        "read_json_by_line": "true",
        "strict_mode": "true",
        "Expect": "100-continue",
        "Content-Type": "application/json",
    }
    s = requests.Session()
    r = s.put(url, data=data, headers=headers, auth=(user, password), allow_redirects=False)
    if r.status_code in (301, 302, 303, 307, 308):
        loc = r.headers.get("Location")
        if not loc:
            return {"ok": False, "status": r.status_code, "text": r.text, "msg": "redirect without location"}
        r2 = s.put(loc, data=data, headers=headers, auth=(user, password), allow_redirects=False)
        return {"ok": 200 <= r2.status_code < 300, "status": r2.status_code, "text": r2.text}
    return {"ok": 200 <= r.status_code < 300, "status": r.status_code, "text": r.text}


def main():
    res = stream_load_once()
    if res.get("ok"):
        print("Success")
    else:
        print("Fail")
        print("status:", res.get("status"))
        print(res.get("text", "")[:500])


if __name__ == "__main__":
    main()
