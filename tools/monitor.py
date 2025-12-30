import time
import datetime
import redis
import pymysql


def get_redis_counts():
    r = redis.StrictRedis(host="192.168.3.73", port=6379, db=0, decode_responses=True)
    return {
        "henan:start_urls": r.llen("henan:start_urls"),
        "jiangsu:start_urls": r.llen("jiangsu:start_urls"),
    }


def get_doris_count():
    try:
        conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", database="crawler_dev", charset="utf8")
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM crawler_dev.unified_announcements")
            return cur.fetchone()[0]
    except Exception:
        return -1
    finally:
        try:
            conn.close()
        except Exception:
            pass


def main():
    while True:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rc = get_redis_counts()
        dc = get_doris_count()
        print(f"[{ts}] Redis seeds: henan={rc['henan:start_urls']} jiangsu={rc['jiangsu:start_urls']} | Doris rows={dc}")
        time.sleep(10)


if __name__ == "__main__":
    main()
