def _get_object_store_client():
    raise NotImplementedError


def _compute_bucket_path(site_id: str, fingerprint: str) -> str:
    raise NotImplementedError


def _apply_storage_tiering(site_id: str, fingerprint: str) -> None:
    raise NotImplementedError


def save_html_snapshot(site_id: str, fingerprint: str, html: str) -> str:
    if not isinstance(site_id, str) or site_id == "":
        raise ValueError("site_id is required")
    if not isinstance(fingerprint, str) or fingerprint == "":
        raise ValueError("fingerprint is required")
    if not isinstance(html, str) or html == "":
        raise ValueError("html is required")
    return f"snapshot://{site_id}/{fingerprint}.html"
