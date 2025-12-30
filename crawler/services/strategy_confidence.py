import re
from datetime import datetime, timedelta
from typing import Dict, List
from crawler.services.strategy_threshold_learner import learn_failure_rate_threshold
from crawler.services.strategy_execution_audit import StrategyExecutionAudit
from crawler.services.diagnostics import get_proxy_metrics_snapshot


def _is_upgrade(from_level: str, to_level: str) -> bool:
    if from_level == "none" and to_level == "datacenter":
        return True
    if from_level == "datacenter" and to_level == "residential":
        return True
    return False


def _current_success_rate() -> float:
    snap = get_proxy_metrics_snapshot()
    use = sum(d.get("use_count", 0) for d in snap.values())
    suc = sum(d.get("success_count", 0) for d in snap.values())
    return (suc / use) if use > 0 else 0.0


def evaluate_threshold_confidence(site_id: str) -> dict:
    learned = learn_failure_rate_threshold(site_id)
    audit = StrategyExecutionAudit()
    logs = [
        l
        for l in audit.list(site_id)
        if getattr(l, "result", "") == "applied"
        and getattr(l, "recommendation_type", "") == "proxy_level"
        and _is_upgrade(getattr(l, "from_level", ""), getattr(l, "to_level", ""))
    ]
    sample_count = len(logs)
    current_rate = _current_success_rate()
    successful_upgrades = 0
    first_time = None
    for l in logs:
        reason = getattr(l, "reason", "")
        m = re.search(r"Success rate:\s*([0-9]*\.?[0-9]+)", reason)
        if m:
            try:
                old_rate = float(m.group(1))
            except Exception:
                old_rate = 0.0
        else:
            old_rate = 0.0
        if (current_rate - old_rate) >= 0.2:
            successful_upgrades += 1
        try:
            ts = datetime.strptime(getattr(l, "executed_at", ""), "%Y-%m-%dT%H:%M:%S")
            if first_time is None or ts < first_time:
                first_time = ts
        except Exception:
            pass
    if sample_count < 3:
        confidence = "low"
    else:
        ratio = (successful_upgrades / sample_count) if sample_count > 0 else 0.0
        if sample_count >= 5 and ratio >= 0.8:
            confidence = "high"
        elif ratio < 0.6:
            confidence = "medium"
        else:
            confidence = "medium"
    if first_time is not None:
        if (datetime.now() - first_time) < timedelta(hours=24):
            confidence = "low"
    return {
        "site_id": site_id,
        "learned_threshold": learned,
        "sample_count": sample_count,
        "successful_upgrades": successful_upgrades,
        "confidence": confidence,
    }

