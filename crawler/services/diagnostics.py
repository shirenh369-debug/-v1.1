from crawler.services.proxy_metrics import ProxyMetrics


def get_proxy_metrics_snapshot() -> dict:
    m = ProxyMetrics()
    return m.snapshot()

from dataclasses import asdict
from typing import Optional, List
from crawler.services.recommendation_store import RecommendationStore
from crawler.services.strategy_execution_audit import StrategyExecutionAudit
from crawler.services.strategy_health import evaluate_strategy_health
from crawler.services.proxy_effectiveness import evaluate_proxy_effectiveness
from crawler.services.strategy_feedback import evaluate_strategy_feedback
from crawler.services.site_anomaly_detector import detect_site_anomalies
from crawler.services.strategy_threshold_learner import learn_failure_rate_threshold
from crawler.services.strategy_confidence import evaluate_threshold_confidence
from crawler.services.strategy_overrides import StrategyOverrideRegistry


def get_strategy_recommendations(site_id: Optional[str] = None) -> List[dict]:
    store = RecommendationStore()
    items = store.list(site_id)
    return [asdict(i) for i in items]


def get_strategy_execution_logs(site_id: Optional[str] = None) -> List[dict]:
    audit = StrategyExecutionAudit()
    items = audit.list(site_id)
    return [asdict(i) for i in items]


def get_strategy_health_report() -> dict:
    return evaluate_strategy_health()


def get_proxy_effectiveness(site_id: str) -> dict:
    return evaluate_proxy_effectiveness(site_id)


def get_strategy_feedback(site_id: str) -> dict:
    return evaluate_strategy_feedback(site_id)


def get_site_anomaly_report() -> dict:
    return detect_site_anomalies()


def get_learned_threshold(site_id: str) -> float:
    return learn_failure_rate_threshold(site_id)


def get_threshold_confidence(site_id: str) -> dict:
    return evaluate_threshold_confidence(site_id)


def get_effective_threshold(site_id: str) -> dict:
    reg = StrategyOverrideRegistry()
    ov = reg.get_threshold_override(site_id)
    if ov is not None:
        return {
            "site_id": site_id,
            "effective_threshold": ov["threshold"],
            "source": "override",
            "confidence": None,
        }
    conf = evaluate_threshold_confidence(site_id)
    confidence = conf.get("confidence")
    learned = conf.get("learned_threshold", 0.3)
    if confidence in {"high", "medium"}:
        return {
            "site_id": site_id,
            "effective_threshold": learned,
            "source": "learned",
            "confidence": confidence,
        }
    return {
        "site_id": site_id,
        "effective_threshold": 0.3,
        "source": "default",
        "confidence": "low",
    }
