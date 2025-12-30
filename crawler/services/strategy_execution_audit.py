from typing import List, Optional
from crawler.models.strategy_execution_log import StrategyExecutionLog


class StrategyExecutionAudit:
    _logs: List[StrategyExecutionLog] = []

    def log(self, record: StrategyExecutionLog) -> None:
        self._logs.append(record)

    def list(self, site_id: Optional[str] = None) -> List[StrategyExecutionLog]:
        if site_id is None:
            return list(self._logs)
        return [r for r in self._logs if r.site_id == site_id]

    def clear(self) -> None:
        self._logs.clear()

