import pymysql


def main():
    conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", charset="utf8")
    try:
        with conn.cursor() as cur:
            cur.execute("ALTER TABLE crawler_dev.tender_notices ADD COLUMN project_name VARCHAR(512)")
            cur.execute("ALTER TABLE crawler_dev.tender_notices ADD COLUMN project_no VARCHAR(256)")
        conn.commit()
        print("Altered tender_notices: added project_name, project_no")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
