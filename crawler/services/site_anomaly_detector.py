from datetime import datetime, timedelta
from typing import Dict, List
from crawler.runtime.runtime_manager import RuntimeManager
from crawler.services.proxy_effectiveness import evaluate_proxy_effectiveness
from crawler.services.strategy_execution_audit import StrategyExecutionAudit


def detect_site_anomalies() -> dict:
    res = {
        "high_failure_sites": [],
        "high_cost_sites": [],
        "frequent_change_sites": [],
    }
    mgr = RuntimeManager()
    contexts = getattr(mgr, "_contexts", {})
    cutoff = datetime.now() - timedelta(hours=24)
    audit = StrategyExecutionAudit()
    for site_id, ctx in contexts.items():
        req = getattr(ctx, "request_count", 0)
        fail = getattr(ctx, "failure_count", 0)
        if req >= 50:
            rate = (fail / req) if req > 0 else 0.0
            if rate >= 0.5:
                res["high_failure_sites"].append(site_id)
        eff = evaluate_proxy_effectiveness(site_id)
        cps = float(eff.get("cost_per_success", 0.0))
        succ = int(eff.get("success", 0))
        if cps >= 2.0 and succ >= 10:
            res["high_cost_sites"].append(site_id)
        logs = audit.list(site_id)
        recent_applied = 0
        for l in logs:
            if l.result != "applied":
                continue
            try:
                ts = datetime.strptime(l.executed_at, "%Y-%m-%dT%H:%M:%S")
            except Exception:
                continue
            if ts >= cutoff:
                recent_applied += 1
        if recent_applied >= 3:
            res["frequent_change_sites"].append(site_id)
    return res

