from datetime import datetime
from typing import List, Dict
from crawler.services.strategy_execution_audit import StrategyExecutionAudit
from crawler.services.proxy_cost_tracker import ProxyCostTracker
from crawler.models.proxy_usage_record import ProxyUsageRecord

WINDOW_SIZE = 20


def _calculate_metrics(records: List[ProxyUsageRecord]) -> Dict[str, float]:
    if not records:
        return {
            "avg_cost": 0.0,
            "success_rate": 0.0,
            "cost_per_success": 0.0,
        }
    avg_cost = sum(float(r.cost) for r in records) / len(records)
    success_rate = 0.0
    cost_per_success = (avg_cost / success_rate) if success_rate > 0 else 0.0
    return {
        "avg_cost": avg_cost,
        "success_rate": success_rate,
        "cost_per_success": cost_per_success,
    }


def evaluate_strategy_feedback(site_id: str) -> dict:
    audit = StrategyExecutionAudit()
    logs = [l for l in audit.list(site_id) if l.result == "applied"]
    if not logs:
        return {
            "site_id": site_id,
            "status": "no_upgrade_history",
            "last_upgrade": None,
            "before": {"avg_cost": 0.0, "success_rate": 0.0, "cost_per_success": 0.0},
            "after": {"avg_cost": 0.0, "success_rate": 0.0, "cost_per_success": 0.0},
            "regression": False,
        }
    last = max(logs, key=lambda l: l.executed_at)
    cutoff = datetime.strptime(last.executed_at, "%Y-%m-%dT%H:%M:%S")

    tracker = ProxyCostTracker()
    records = tracker.list(site_id)
    def parse_time(r: ProxyUsageRecord) -> datetime:
        try:
            return datetime.strptime(r.used_at, "%Y-%m-%dT%H:%M:%S")
        except Exception:
            return datetime.min

    before_all = [r for r in records if parse_time(r) < cutoff]
    after_all = [r for r in records if parse_time(r) >= cutoff]
    before_sorted = sorted(before_all, key=lambda r: r.used_at, reverse=True)[:WINDOW_SIZE]
    after_sorted = sorted(after_all, key=lambda r: r.used_at)[:WINDOW_SIZE]

    if len(before_sorted) < WINDOW_SIZE or len(after_sorted) < WINDOW_SIZE:
        return {
            "site_id": site_id,
            "status": "insufficient_data",
            "last_upgrade": last.executed_at,
            "before": _calculate_metrics(before_sorted),
            "after": _calculate_metrics(after_sorted),
            "regression": False,
        }

    before = _calculate_metrics(before_sorted)
    after = _calculate_metrics(after_sorted)
    regression = False
    if after["success_rate"] <= before["success_rate"]:
        regression = True
    if after["cost_per_success"] >= before["cost_per_success"] * 1.3:
        regression = True

    return {
        "site_id": site_id,
        "status": "evaluated",
        "last_upgrade": last.executed_at,
        "before": before,
        "after": after,
        "regression": regression,
    }

