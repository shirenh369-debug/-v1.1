_seen = set()

# 1. Bloom Filter（预留）

# 2. Redis Set（预留）

# 3. DB Unique Index（最终兜底）


def is_duplicate(site_id: str, fingerprint: str) -> bool:
    if site_id is None or site_id == "":
        raise ValueError("site_id is required")
    if fingerprint is None or fingerprint == "":
        raise ValueError("fingerprint is required")
    key = (site_id, fingerprint)
    if key in _seen:
        return True
    _seen.add(key)
    return False
