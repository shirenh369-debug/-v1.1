from dataclasses import dataclass


@dataclass
class Announcement:
    id: str
    site_id: str
    announcement_type: str
    project_name: str
    publish_date: str
    source_url: str
    fingerprint: str
    html_snapshot_url: str
    parser_version: str
    create_time: str

