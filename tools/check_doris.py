import pymysql
import sys
import json


def main():
    conn = pymysql.connect(host="192.168.3.72", port=9030, user="root", password="zjsj123", database="crawler_dev", charset="utf8")
    try:
        cur = conn.cursor()
        if len(sys.argv) > 1 and sys.argv[1] == "--bid":
            cur.execute("SELECT count(*) FROM crawler_dev.bid_results")
            cnt = cur.fetchone()[0]
            print(f"Doris crawler_dev.bid_results count={cnt}")
        elif len(sys.argv) > 1 and sys.argv[1] == "--bid-delete-mock":
            cur.execute("DELETE FROM crawler_dev.bid_results WHERE winner_name LIKE '%测试%'")
            print("Deleted mock rows from bid_results")
            conn.commit()
        elif len(sys.argv) > 1 and sys.argv[1] == "--by-site":
            cur.execute("SELECT site_id, count(*) FROM crawler_dev.unified_announcements GROUP BY site_id")
            rows = cur.fetchall()
            for sid, cnt in rows:
                print(f"{sid} {cnt}")
        elif len(sys.argv) > 1 and sys.argv[1] == "--bid-last":
            cur.execute("SELECT project_name, winner_name, winning_amount, project_manager FROM crawler_dev.bid_results ORDER BY create_time DESC LIMIT 1")
            row = cur.fetchone()
            if row:
                wa = row[2]
                try:
                    wa = float(wa)
                except Exception:
                    wa = str(wa) if wa is not None else None
                print(json.dumps({"project_name": row[0], "winner_name": row[1], "winning_amount": wa, "project_manager": row[3]}, ensure_ascii=False))
        elif len(sys.argv) > 1 and sys.argv[1] == "--bid-real-last":
            cur.execute("SELECT project_name, winner_name, winning_amount, create_time FROM crawler_dev.bid_results WHERE winner_name NOT LIKE '%测试%' ORDER BY create_time DESC LIMIT 1")
            row = cur.fetchone()
            if row:
                wa = row[2]
                try:
                    wa = float(wa)
                except Exception:
                    wa = str(wa) if wa is not None else None
                print(json.dumps({"project_name": row[0], "winner_name": row[1], "winning_amount": wa, "create_time": str(row[3])}, ensure_ascii=False))
        elif len(sys.argv) > 1 and sys.argv[1] == "--tender-last":
            cur.execute("SELECT project_name, budget, buyer FROM crawler_dev.tender_notices ORDER BY create_time DESC LIMIT 1")
            row = cur.fetchone()
            if row:
                print(json.dumps({"project_name": row[0], "budget_amount": row[1], "buyer": row[2]}, ensure_ascii=False))
        elif len(sys.argv) > 1 and sys.argv[1] == "--all-tables":
            cur.execute("""
            SELECT 'plans' as type, count(*) FROM crawler_dev.tender_plans
            UNION ALL
            SELECT 'tenders', count(*) FROM crawler_dev.tender_notices
            UNION ALL
            SELECT 'candidates', count(*) FROM crawler_dev.candidate_notices
            UNION ALL
            SELECT 'bids', count(*) FROM crawler_dev.bid_results
            UNION ALL
            SELECT 'contracts', count(*) FROM crawler_dev.contracts
            """)
            rows = cur.fetchall()
            for t, cnt in rows:
                print(f"{t} {cnt}")
        else:
            cur.execute("SELECT count(*) FROM crawler_dev.unified_announcements")
            cnt = cur.fetchone()[0]
            print(f"Doris crawler_dev.unified_announcements count={cnt}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
