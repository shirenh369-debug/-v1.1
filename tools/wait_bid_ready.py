import time
import json
import pymysql


def get_last_bid():
    conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", database="crawler_dev", charset="utf8")
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT project_name, winner_name, winning_amount, project_manager FROM crawler_dev.bid_results ORDER BY create_time DESC LIMIT 1")
            row = cur.fetchone()
            return row
    finally:
        conn.close()


def main():
    deadline = time.time() + 60
    while time.time() < deadline:
        row = get_last_bid()
        if row:
            obj = {"project_name": row[0], "winner_name": row[1], "winning_amount": row[2], "project_manager": row[3]}
            print(json.dumps(obj, ensure_ascii=False))
            return
        time.sleep(10)
    print("{}")


if __name__ == "__main__":
    main()
