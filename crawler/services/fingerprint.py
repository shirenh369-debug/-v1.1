import hashlib
import urllib.parse
import re


def _normalize_project_name(name: str) -> str:
    if name is None:
        raise ValueError("project_name is required")
    s = name.lower()
    s = s.replace("\u3000", "")
    s = re.sub(r"\s+", "", s)
    remove_chars = "()（）[]【】<>《》-—_"
    table = str.maketrans("", "", remove_chars)
    return s.translate(table)


def generate_fingerprint(
    site_id: str,
    project_name: str,
    publish_date: str,
    announcement_type: str,
    source_url: str,
) -> str:
    if site_id is None or site_id == "":
        raise ValueError("site_id is required")
    if project_name is None or project_name == "":
        raise ValueError("project_name is required")
    if publish_date is None or publish_date == "":
        raise ValueError("publish_date is required")
    if announcement_type is None or announcement_type == "":
        raise ValueError("announcement_type is required")
    if source_url is None or source_url == "":
        raise ValueError("source_url is required")
    normalized_name = _normalize_project_name(project_name)
    path = urllib.parse.urlparse(source_url).path
    raw = site_id + normalized_name + publish_date + announcement_type + path
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
