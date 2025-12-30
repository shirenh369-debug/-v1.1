import pymysql


def main():
    conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", charset="utf8")
    try:
        with conn.cursor() as cur:
            cur.execute("CREATE DATABASE IF NOT EXISTS crawler_dev")
            # Plan (招标计划)
            cur.execute(
                """
CREATE TABLE IF NOT EXISTS crawler_dev.tender_plans (
  id VARCHAR(256) NOT NULL,
  site_id VARCHAR(64),
  url VARCHAR(1024),
  title VARCHAR(512),
  publish_date VARCHAR(64),
  create_time DATETIME,
  sub_type VARCHAR(64),
  industry VARCHAR(64),
  location VARCHAR(128),
  source_seed VARCHAR(4096),
  plan_period VARCHAR(128),
  budget_amount VARCHAR(128),
  owner_name VARCHAR(256)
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
            # Tender Notice (招标公告)
            cur.execute(
                """
CREATE TABLE IF NOT EXISTS crawler_dev.tender_notices (
  id VARCHAR(256) NOT NULL,
  site_id VARCHAR(64),
  url VARCHAR(1024),
  title VARCHAR(512),
  publish_date VARCHAR(64),
  create_time DATETIME,
  sub_type VARCHAR(64),
  industry VARCHAR(64),
  location VARCHAR(128),
  source_seed VARCHAR(4096),
  tenderer_name VARCHAR(256),
  tender_scope VARCHAR(512),
  tender_deadline VARCHAR(128),
  budget VARCHAR(128),
  buyer VARCHAR(256),
  agent VARCHAR(256)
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
            # Candidate Notice (中标候选人公示)
            cur.execute(
                """
CREATE TABLE IF NOT EXISTS crawler_dev.candidate_notices (
  id VARCHAR(256) NOT NULL,
  site_id VARCHAR(64),
  url VARCHAR(1024),
  title VARCHAR(512),
  publish_date VARCHAR(64),
  create_time DATETIME,
  sub_type VARCHAR(64),
  industry VARCHAR(64),
  location VARCHAR(128),
  source_seed VARCHAR(4096),
  candidate_rank VARCHAR(64),
  candidate_name VARCHAR(256),
  price VARCHAR(128)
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
            # Bid Result (中标公告)
            cur.execute(
                """
CREATE TABLE IF NOT EXISTS crawler_dev.bid_results (
  id VARCHAR(256) NOT NULL,
  site_id VARCHAR(64),
  url VARCHAR(1024),
  title VARCHAR(512),
  publish_date VARCHAR(64),
  create_time DATETIME,
  sub_type VARCHAR(64),
  industry VARCHAR(64),
  location VARCHAR(128),
  source_seed VARCHAR(4096),
  winner_name VARCHAR(256),
  winning_amount VARCHAR(128),
  project_manager VARCHAR(128),
  project_manager_cert VARCHAR(128),
  contract_period VARCHAR(128),
  quality_requirements VARCHAR(256),
  project_location VARCHAR(256)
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
            # Contract (合同订立)
            cur.execute(
                """
CREATE TABLE IF NOT EXISTS crawler_dev.contracts (
  id VARCHAR(256) NOT NULL,
  site_id VARCHAR(64),
  url VARCHAR(1024),
  title VARCHAR(512),
  publish_date VARCHAR(64),
  create_time DATETIME,
  sub_type VARCHAR(64),
  industry VARCHAR(64),
  location VARCHAR(128),
  source_seed VARCHAR(4096),
  contract_no VARCHAR(128),
  contract_amount VARCHAR(128),
  contractor_name VARCHAR(256),
  sign_date VARCHAR(64),
  supplier VARCHAR(256)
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
        print("Initialized full schema: tender_plans, tender_notices, candidate_notices, bid_results, contracts")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
