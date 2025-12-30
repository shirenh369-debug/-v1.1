from typing import Optional
from datetime import date
from crawler.services.diagnostics import get_proxy_metrics_snapshot
from crawler.services.website_profile import get_website_profile
from crawler.services.proxy_effectiveness import evaluate_proxy_effectiveness
from crawler.models.strategy_recommendation import StrategyRecommendation

COST_THRESHOLD = 1.0


def _get_current_level(anti_crawler_level: int) -> str:
    if 0 <= anti_crawler_level <= 3:
        return "none"
    if 4 <= anti_crawler_level <= 6:
        return "datacenter"
    return "residential"


def recommend_proxy_level(site_id: str) -> Optional[StrategyRecommendation]:
    profile = get_website_profile(site_id)
    current = _get_current_level(profile.anti_crawler_level)
    if current == "none":
        return None
    snap = get_proxy_metrics_snapshot()
    if current == "datacenter":
        selected = [v for k, v in snap.items() if "dc.proxy" in k]
    else:
        selected = [v for k, v in snap.items() if "res.proxy" in k]
    total_use = sum(d.get("use_count", 0) for d in selected)
    total_failure = sum(d.get("failure_count", 0) for d in selected)
    if total_use < 20:
        return None
    failure_rate = total_failure / total_use if total_use > 0 else 0.0
    if failure_rate >= 0.3:
        eff = evaluate_proxy_effectiveness(site_id)
        success_rate = eff.get("success_rate", 0.0)
        cost_per_success = eff.get("cost_per_success", 0.0)
        if success_rate == 0.0:
            return None
        if cost_per_success > COST_THRESHOLD:
            return None
        reason = (
            f"Failure rate: {failure_rate:.2f} with use={total_use}; "
            f"Success rate: {success_rate:.2f}; "
            f"Cost per success: {cost_per_success:.2f}"
        )
        if current == "datacenter":
            return StrategyRecommendation(
                site_id=site_id,
                current_proxy_level="datacenter",
                recommended_proxy_level="residential",
                reason=reason,
                created_at=date.today().isoformat(),
            )
        if current == "none":
            return StrategyRecommendation(
                site_id=site_id,
                current_proxy_level="none",
                recommended_proxy_level="datacenter",
                reason=reason,
                created_at=date.today().isoformat(),
            )
        return None
    return None
