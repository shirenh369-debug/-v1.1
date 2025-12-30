from dataclasses import dataclass


@dataclass
class StrategyExecutionLog:
    site_id: str
    recommendation_type: str
    from_level: str
    to_level: str
    execution_mode: str
    result: str
    reason: str
    executed_at: str

    def __post_init__(self):
        if self.execution_mode not in {"auto", "manual"}:
            raise ValueError("invalid execution_mode")
        if self.result not in {"applied", "skipped", "failed"}:
            raise ValueError("invalid result")

