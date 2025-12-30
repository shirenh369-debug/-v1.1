import os
import sqlite3
from typing import Dict


class SqliteWriter:
    def __init__(self, db_path: str | None = None):
        base = os.path.dirname(os.path.abspath(__file__))
        root = os.path.dirname(os.path.dirname(base))
        self.db_path = db_path or os.path.join(root, "data.sqlite")
        self._ensure_table()

    def _ensure_table(self) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS announcements (
                    id TEXT PRIMARY KEY,
                    site_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    publish_date TEXT NOT NULL,
                    url TEXT NOT NULL,
                    create_time TEXT NOT NULL,
                    sub_type TEXT NOT NULL,
                    html_path TEXT,
                    status TEXT NOT NULL DEFAULT 'pending',
                    content_text TEXT,
                    win_amount TEXT,
                    project_manager TEXT,
                    attachments TEXT
                )
                 """
             )
            cols = [r[1] for r in conn.execute("PRAGMA table_info(announcements)").fetchall()]
            if "sub_type" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN sub_type TEXT NOT NULL DEFAULT 'unknown'")
            if "html_path" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN html_path TEXT")
            if "status" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN status TEXT NOT NULL DEFAULT 'pending'")
            if "content_text" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN content_text TEXT")
            if "win_amount" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN win_amount TEXT")
            if "win_amount_value" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN win_amount_value REAL")
            if "project_manager" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN project_manager TEXT")
            if "attachments" not in cols:
                conn.execute("ALTER TABLE announcements ADD COLUMN attachments TEXT")
            conn.commit()
        finally:
            conn.close()

    def write_item(self, record: Dict[str, str]) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                INSERT OR IGNORE INTO announcements
                (id, site_id, title, publish_date, url, create_time, sub_type, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["id"],
                    record["site_id"],
                    record["title"],
                    record["publish_date"],
                    record["url"],
                    record["create_time"],
                    record.get("sub_type", "unknown"),
                    record.get("status", "pending"),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def update_detail_status(
        self,
        *,
        rec_id: str,
        status: str,
        html_path: str | None = None,
        content_text: str | None = None,
        win_amount_raw: str | None = None,
        win_amount_value: float | None = None,
        project_manager: str | None = None,
        attachments: str | None = None,
    ) -> None:
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                UPDATE announcements
                SET status=?,
                    html_path=COALESCE(?, html_path),
                    content_text=COALESCE(?, content_text),
                    win_amount=COALESCE(?, win_amount),
                    win_amount_value=COALESCE(?, win_amount_value),
                    project_manager=COALESCE(?, project_manager),
                    attachments=COALESCE(?, attachments)
                WHERE id=?
                """,
                (
                    status,
                    html_path,
                    content_text,
                    win_amount_raw,
                    win_amount_value,
                    project_manager,
                    attachments,
                    rec_id,
                ),
            )
            conn.commit()
        finally:
            conn.close()
