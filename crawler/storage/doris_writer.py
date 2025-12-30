REQUIRED_FIELDS = {
    "id",
    "site_id",
    "announcement_type",
    "project_name",
    "publish_date",
    "fingerprint",
    "parser_version",
    "create_time",
}


def _build_insert_sql(record: dict) -> str:
    raise NotImplementedError


def _batch_write(records: list[dict]) -> None:
    raise NotImplementedError


def _handle_unique_conflict(record: dict) -> None:
    raise NotImplementedError


def write_announcement(record: dict) -> None:
    if not isinstance(record, dict):
        raise ValueError("record must be dict")
    for f in REQUIRED_FIELDS:
        if f not in record or record[f] is None or record[f] == "":
            raise ValueError(f"missing required field: {f}")
    return None
