from datetime import date
from typing import Dict
from crawler.models.website_profile import WebsiteProfile

_PROFILE_STORE: Dict[str, WebsiteProfile] = {}


def calculate_score(
    anti_crawler_level: int,
    change_frequency: int,
    data_quality: int,
    business_value: int,
) -> int:
    if any(
        not isinstance(v, int) or v < 0 or v > 10
        for v in (anti_crawler_level, change_frequency, data_quality, business_value)
    ):
        raise ValueError("metrics must be integers in [0,10]")
    score = (
        (10 - anti_crawler_level) * 3
        + (10 - change_frequency) * 2
        + data_quality * 3
        + business_value * 2
    )
    if score < 0 or score > 100:
        raise ValueError("calculated score out of [0,100]")
    return score


def get_website_profile(site_id: str) -> WebsiteProfile:
    p = _PROFILE_STORE.get(site_id)
    if p is not None:
        return p
    return WebsiteProfile(
        site_id=site_id,
        anti_crawler_level=5,
        change_frequency=5,
        data_quality=5,
        business_value=5,
        score=calculate_score(5, 5, 5, 5),
        last_updated="",
    )


def update_website_profile(
    site_id: str,
    *,
    anti_crawler_level: int | None = None,
    change_frequency: int | None = None,
    data_quality: int | None = None,
    business_value: int | None = None,
    last_strategy_update_by: str | None = None,
    last_strategy_update_at: str | None = None,
) -> WebsiteProfile:
    current = get_website_profile(site_id)
    acl = current.anti_crawler_level if anti_crawler_level is None else anti_crawler_level
    cf = current.change_frequency if change_frequency is None else change_frequency
    dq = current.data_quality if data_quality is None else data_quality
    bv = current.business_value if business_value is None else business_value
    sc = calculate_score(acl, cf, dq, bv)
    updated = WebsiteProfile(
        site_id=site_id,
        anti_crawler_level=acl,
        change_frequency=cf,
        data_quality=dq,
        business_value=bv,
        score=sc,
        last_updated=date.today().isoformat(),
        last_strategy_update_by=current.last_strategy_update_by if last_strategy_update_by is None else last_strategy_update_by,
        last_strategy_update_at=current.last_strategy_update_at if last_strategy_update_at is None else last_strategy_update_at,
    )
    _PROFILE_STORE[site_id] = updated
    return updated
