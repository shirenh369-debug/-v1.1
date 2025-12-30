from typing import Dict, Optional
from datetime import datetime


class StrategyOverrideRegistry:
    _overrides: Dict[str, dict] = {}

    def set_threshold_override(self, site_id: str, threshold: float, reason: str) -> None:
        if not site_id or not isinstance(site_id, str):
            raise ValueError("invalid site_id")
        if not isinstance(threshold, (int, float)) or threshold <= 0:
            raise ValueError("invalid threshold")
        if not reason or not isinstance(reason, str):
            raise ValueError("invalid reason")
        self._overrides[site_id] = {
            "threshold": float(threshold),
            "reason": reason,
            "set_time": datetime.now().isoformat(timespec="seconds"),
        }

    def get_threshold_override(self, site_id: str) -> Optional[dict]:
        v = self._overrides.get(site_id)
        if v is None:
            return None
        return dict(v)

    def clear_threshold_override(self, site_id: str) -> None:
        self._overrides.pop(site_id, None)

