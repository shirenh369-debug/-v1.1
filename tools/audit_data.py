import sqlite3
import json
import os


def main():
    db_path = os.path.join(os.path.dirname(__file__), "..", "data.sqlite")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.cursor()
        ddl = cur.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='announcements'").fetchone()
        print("Schema:")
        print((ddl[0] or "").strip() if ddl else "N/A")
        cols = [dict(name=r[1], type=r[2], notnull=r[3], dflt_value=r[4]) for r in cur.execute("PRAGMA table_info(announcements)").fetchall()]
        print("Columns:")
        print(json.dumps(cols, ensure_ascii=False, indent=2))
        def latest(site):
            row = cur.execute("SELECT * FROM announcements WHERE site_id=? ORDER BY create_time DESC LIMIT 1", (site,)).fetchone()
            if row:
                return dict(row)
            return None
        h = latest("henan")
        j = latest("jiangsu")
        print("Latest Henan:")
        print(json.dumps(h or {}, ensure_ascii=False, indent=2))
        print("Latest Jiangsu:")
        print(json.dumps(j or {}, ensure_ascii=False, indent=2))
    finally:
        conn.close()


if __name__ == "__main__":
    main()
