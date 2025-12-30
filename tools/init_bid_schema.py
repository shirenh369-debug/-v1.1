import pymysql


def main():
    conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", charset="utf8")
    try:
        with conn.cursor() as cur:
            cur.execute("CREATE DATABASE IF NOT EXISTS crawler_dev")
            cur.execute(
                """
CREATE TABLE IF NOT EXISTS crawler_dev.bid_results (
  id VARCHAR(256) NOT NULL,
  project_no VARCHAR(256),
  project_name VARCHAR(512),
  section_no VARCHAR(256),
  section_name VARCHAR(512),
  tenderer_name VARCHAR(512),
  winner_name VARCHAR(512),
  winning_amount DECIMAL(18,2),
  project_manager VARCHAR(256),
  project_manager_cert VARCHAR(256),
  contract_period VARCHAR(256),
  quality_requirements VARCHAR(512),
  project_location VARCHAR(512),
  public_time DATETIME,
  create_time DATETIME,
  province VARCHAR(64),
  city VARCHAR(64),
  district VARCHAR(64),
  url VARCHAR(1024),
  ext_json VARCHAR(4096)
) ENGINE=OLAP
UNIQUE KEY(`id`)
DISTRIBUTED BY HASH(`id`) BUCKETS 16
PROPERTIES (
  "replication_allocation" = "tag.location.default: 1",
  "storage_format" = "V2",
  "light_schema_change" = "true"
)
                """
            )
        conn.commit()
        print("Initialized crawler_dev.bid_results")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
