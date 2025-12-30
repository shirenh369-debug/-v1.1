from collections import Counter
from typing import Dict
from crawler.services.proxy_cost_tracker import ProxyCostTracker
from crawler.services.diagnostics import get_proxy_metrics_snapshot


def _aggregate_by_level(snapshot: dict, level: str) -> Dict[str, int]:
    if level == "datacenter":
        selected = [v for k, v in snapshot.items() if "dc.proxy" in k]
    elif level == "residential":
        selected = [v for k, v in snapshot.items() if "res.proxy" in k]
    else:
        selected = []
    use = sum(d.get("use_count", 0) for d in selected)
    success = sum(d.get("success_count", 0) for d in selected)
    failure = sum(d.get("failure_count", 0) for d in selected)
    return {"use": use, "success": success, "failure": failure}


def evaluate_proxy_effectiveness(site_id: str) -> dict:
    tracker = ProxyCostTracker()
    records = tracker.list(site_id)
    if not records:
        return {
            "site_id": site_id,
            "proxy_level": "none",
            "total_cost": 0.0,
            "use": 0,
            "success": 0,
            "failure": 0,
            "avg_cost_per_request": 0.0,
            "success_rate": 0.0,
            "cost_per_success": 0.0,
        }
    total_cost = sum(float(r.cost) for r in records)
    levels = [r.proxy_level for r in records]
    most_common = Counter(levels).most_common(1)[0][0] if levels else "none"
    snap = get_proxy_metrics_snapshot()
    agg = _aggregate_by_level(snap, most_common)
    use = agg["use"]
    success = agg["success"]
    failure = agg["failure"]
    avg_cost_per_request = (total_cost / use) if use > 0 else 0.0
    success_rate = (success / use) if use > 0 else 0.0
    cost_per_success = (total_cost / success) if success > 0 else 0.0
    return {
        "site_id": site_id,
        "proxy_level": most_common,
        "total_cost": total_cost,
        "use": use,
        "success": success,
        "failure": failure,
        "avg_cost_per_request": avg_cost_per_request,
        "success_rate": success_rate,
        "cost_per_success": cost_per_success,
    }

