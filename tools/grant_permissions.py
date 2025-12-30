import pymysql


def main():
    conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", charset="utf8")
    try:
        with conn.cursor() as cur:
            cur.execute("GRANT ALL ON crawler_dev.* TO 'root'@'%'")
        conn.commit()
        print("Granted ALL on crawler_dev.* to root@%")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
