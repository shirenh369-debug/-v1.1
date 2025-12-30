from datetime import datetime, timedelta
from typing import Dict, List
from crawler.services.recommendation_store import RecommendationStore
from crawler.services.strategy_execution_audit import StrategyExecutionAudit


def evaluate_strategy_health() -> dict:
    store = RecommendationStore()
    audit = StrategyExecutionAudit()
    recs = store.list()
    logs = audit.list()

    total_recommendations = len(recs)
    auto_applied = sum(1 for l in logs if l.execution_mode == "auto" and l.result == "applied")
    manual_applied = sum(1 for l in logs if l.execution_mode == "manual" and l.result == "applied")
    skipped = sum(1 for l in logs if l.result == "skipped")
    failed = sum(1 for l in logs if l.result == "failed")

    auto_apply_ratio = (auto_applied / total_recommendations) if total_recommendations > 0 else 0.0
    failure_ratio = (failed / len(logs)) if len(logs) > 0 else 0.0

    cutoff = datetime.now() - timedelta(hours=24)
    counts: Dict[str, int] = {}
    for l in logs:
        if l.result != "applied":
            continue
        try:
            ts = datetime.strptime(l.executed_at, "%Y-%m-%dT%H:%M:%S")
        except Exception:
            continue
        if ts >= cutoff:
            counts[l.site_id] = counts.get(l.site_id, 0) + 1
    high_risk_sites: List[str] = [sid for sid, c in counts.items() if c >= 2]

    return {
        "total_recommendations": total_recommendations,
        "auto_applied": auto_applied,
        "manual_applied": manual_applied,
        "skipped": skipped,
        "failed": failed,
        "auto_apply_ratio": auto_apply_ratio,
        "failure_ratio": failure_ratio,
        "high_risk_sites": high_risk_sites,
    }

