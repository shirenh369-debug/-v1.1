import re
from datetime import datetime
from typing import List
from crawler.services.strategy_execution_audit import StrategyExecutionAudit
from crawler.services.diagnostics import get_proxy_metrics_snapshot

DEFAULT_THRESHOLD = 0.3
MIN_IMPROVEMENT = 0.2
K = 5


def learn_failure_rate_threshold(site_id: str) -> float:
    audit = StrategyExecutionAudit()
    logs = [l for l in audit.list(site_id) if l.result == "applied" and l.recommendation_type == "proxy_level"]
    upgrades: List = []
    for l in logs:
        tl = getattr(l, "to_level", "")
        fl = getattr(l, "from_level", "")
        if fl == "none" and tl == "datacenter":
            upgrades.append(l)
        elif fl == "datacenter" and tl == "residential":
            upgrades.append(l)
    try:
        upgrades.sort(key=lambda x: datetime.strptime(x.executed_at, "%Y-%m-%dT%H:%M:%S"), reverse=True)
    except Exception:
        pass
    upgrades = upgrades[:K]
    if not upgrades:
        return DEFAULT_THRESHOLD
    snap = get_proxy_metrics_snapshot()
    total_use = sum(d.get("use_count", 0) for d in snap.values())
    total_success = sum(d.get("success_count", 0) for d in snap.values())
    current_rate = (total_success / total_use) if total_use > 0 else 0.0
    candidates: List[float] = []
    for l in upgrades:
        reason = getattr(l, "reason", "")
        m_fail = re.search(r"Failure rate:\s*([0-9]*\.?[0-9]+)", reason)
        m_succ = re.search(r"Success rate:\s*([0-9]*\.?[0-9]+)", reason)
        if not m_fail or not m_succ:
            continue
        try:
            trigger_failure_rate = float(m_fail.group(1))
            old_rate = float(m_succ.group(1))
        except Exception:
            continue
        if (current_rate - old_rate) >= MIN_IMPROVEMENT:
            candidates.append(trigger_failure_rate)
    if candidates:
        return min(candidates)
    return DEFAULT_THRESHOLD

