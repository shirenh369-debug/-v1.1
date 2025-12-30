import time
import json
import pymysql


def main():
    deadline = time.time() + 300
    while time.time() < deadline:
        conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", database="crawler_dev", charset="utf8")
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT project_name, winner_name, winning_amount, create_time FROM crawler_dev.bid_results WHERE winner_name NOT LIKE '%测试%' ORDER BY create_time DESC LIMIT 1")
                row = cur.fetchone()
                if row:
                    wa = row[2]
                    try:
                        wa = float(wa)
                    except Exception:
                        wa = str(wa) if wa is not None else None
                    print(json.dumps({"project_name": row[0], "winner_name": row[1], "winning_amount": wa, "create_time": str(row[3])}, ensure_ascii=False))
                    return
        finally:
            conn.close()
        time.sleep(5)
    print("{}")


if __name__ == "__main__":
    main()
