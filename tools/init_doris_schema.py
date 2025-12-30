import pymysql


DDL = """
CREATE DATABASE IF NOT EXISTS crawler_dev;
DROP TABLE IF EXISTS crawler_dev.unified_announcements;
CREATE TABLE crawler_dev.unified_announcements (
  id VARCHAR(512) NOT NULL,
  site_id VARCHAR(128) NOT NULL,
  title VARCHAR(2000),
  publish_date DATETIME,
  url VARCHAR(2000),
  sub_type VARCHAR(64),
  industry VARCHAR(128),
  location VARCHAR(128),
  source_seed VARCHAR(4000),
  create_time DATETIME
) ENGINE=OLAP
UNIQUE KEY(`id`, `site_id`)
DISTRIBUTED BY HASH(`id`) BUCKETS 8
PROPERTIES (
  "replication_num" = "1"
);
"""


def main():
    conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", charset="utf8")
    try:
        with conn.cursor() as cur:
            for stmt in [s.strip() for s in DDL.split(";") if s.strip()]:
                cur.execute(stmt + ";")
        conn.commit()
        print("Doris schema initialized: crawler_dev.unified_announcements")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
