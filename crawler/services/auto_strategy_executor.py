from datetime import datetime, timedelta
from typing import List
from crawler.models.strategy_recommendation import StrategyRecommendation
from crawler.services.recommendation_store import RecommendationStore
from crawler.services.diagnostics import get_proxy_metrics_snapshot
from crawler.services.website_profile import get_website_profile
from crawler.services.recommendation_applier import apply_recommendation
from crawler.services.strategy_execution_audit import StrategyExecutionAudit
from crawler.models.strategy_execution_log import StrategyExecutionLog


def _aggregate_for_level(snapshot: dict, level: str):
    if level == "datacenter":
        selected = [v for k, v in snapshot.items() if "dc.proxy" in k]
    elif level == "residential":
        selected = [v for k, v in snapshot.items() if "res.proxy" in k]
    else:
        selected = list(snapshot.values())
    total_use = sum(d.get("use_count", 0) for d in selected)
    total_failure = sum(d.get("failure_count", 0) for d in selected)
    failure_rate = (total_failure / total_use) if total_use > 0 else 0.0
    return total_use, failure_rate


def _cooldown_pass(site_id: str) -> bool:
    p = get_website_profile(site_id)
    ts = getattr(p, "last_strategy_update_at", "")
    if not ts:
        return True
    try:
        last = datetime.fromisoformat(ts)
    except Exception:
        return False
    return (datetime.now() - last) >= timedelta(hours=24)


def auto_apply_proxy_recommendations(*, approved_by: str = "system") -> List[StrategyRecommendation]:
    store = RecommendationStore()
    recs = store.list()
    snap = get_proxy_metrics_snapshot()
    executed: List[StrategyRecommendation] = []
    audit = StrategyExecutionAudit()
    for rec in recs:
        if not (rec.current_proxy_level == "none" and rec.recommended_proxy_level == "datacenter"):
            audit.log(
                StrategyExecutionLog(
                    site_id=rec.site_id,
                    recommendation_type="proxy_level",
                    from_level=rec.current_proxy_level,
                    to_level=rec.recommended_proxy_level,
                    execution_mode="auto",
                    result="skipped",
                    reason=f"Unsafe path: {rec.current_proxy_level} -> {rec.recommended_proxy_level}",
                    executed_at=datetime.now().isoformat(timespec="seconds"),
                )
            )
            continue
        total_use, failure_rate = _aggregate_for_level(snap, rec.current_proxy_level)
        if not (total_use >= 50 and failure_rate >= 0.4):
            audit.log(
                StrategyExecutionLog(
                    site_id=rec.site_id,
                    recommendation_type="proxy_level",
                    from_level=rec.current_proxy_level,
                    to_level=rec.recommended_proxy_level,
                    execution_mode="auto",
                    result="skipped",
                    reason=f"Insufficient data: use={total_use} < 50 or failure_rate={failure_rate:.2f} < 0.4",
                    executed_at=datetime.now().isoformat(timespec="seconds"),
                )
            )
            continue
        prof = get_website_profile(rec.site_id)
        ts = getattr(prof, "last_strategy_update_at", "")
        if not _cooldown_pass(rec.site_id):
            audit.log(
                StrategyExecutionLog(
                    site_id=rec.site_id,
                    recommendation_type="proxy_level",
                    from_level=rec.current_proxy_level,
                    to_level=rec.recommended_proxy_level,
                    execution_mode="auto",
                    result="skipped",
                    reason=f"Cooldown active: last_update='{ts}' < 24h",
                    executed_at=datetime.now().isoformat(timespec="seconds"),
                )
            )
            continue
        try:
            apply_recommendation(rec, approved_by=approved_by)
            executed.append(rec)
            audit.log(
                StrategyExecutionLog(
                    site_id=rec.site_id,
                    recommendation_type="proxy_level",
                    from_level=rec.current_proxy_level,
                    to_level=rec.recommended_proxy_level,
                    execution_mode="auto",
                    result="applied",
                    reason="Success",
                    executed_at=datetime.now().isoformat(timespec="seconds"),
                )
            )
        except Exception as e:
            audit.log(
                StrategyExecutionLog(
                    site_id=rec.site_id,
                    recommendation_type="proxy_level",
                    from_level=rec.current_proxy_level,
                    to_level=rec.recommended_proxy_level,
                    execution_mode="auto",
                    result="failed",
                    reason=str(e),
                    executed_at=datetime.now().isoformat(timespec="seconds"),
                )
            )
    return executed
