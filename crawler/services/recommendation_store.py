from typing import List, Optional
from crawler.models.strategy_recommendation import StrategyRecommendation


class RecommendationStore:
    _recommendations: List[StrategyRecommendation] = []

    def add(self, rec: StrategyRecommendation) -> None:
        self._recommendations.append(rec)

    def list(self, site_id: Optional[str] = None) -> List[StrategyRecommendation]:
        if site_id is None:
            return list(self._recommendations)
        return [r for r in self._recommendations if r.site_id == site_id]

    def clear(self) -> None:
        self._recommendations.clear()

