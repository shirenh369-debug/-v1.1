from datetime import datetime
from crawler.models.strategy_recommendation import StrategyRecommendation
from crawler.services.website_profile import get_website_profile, update_website_profile

LEVEL_TO_ACL = {"none": 2, "datacenter": 5, "residential": 8}


def apply_recommendation(rec: StrategyRecommendation, *, approved_by: str):
    if not approved_by or not isinstance(approved_by, str):
        raise ValueError("approved_by is required")
    level = rec.recommended_proxy_level
    if level not in LEVEL_TO_ACL:
        raise ValueError("invalid recommended level")
    profile = get_website_profile(rec.site_id)
    target_acl = LEVEL_TO_ACL[level]
    current_acl = profile.anti_crawler_level
    if not isinstance(current_acl, int):
        raise ValueError("invalid current ACL")
    if target_acl <= current_acl:
        raise ValueError("Only upgrades are allowed in Phase 3")
    updated = update_website_profile(
        rec.site_id,
        anti_crawler_level=target_acl,
        last_strategy_update_by=approved_by,
        last_strategy_update_at=datetime.now().isoformat(timespec="seconds"),
    )
    return updated

