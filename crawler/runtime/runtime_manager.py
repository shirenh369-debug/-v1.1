from typing import Dict
from crawler.runtime.spider_runtime_context import SpiderRuntimeContext
from crawler.services.crawl_strategy import get_crawl_strategy


class RuntimeManager:
    _contexts: Dict[str, SpiderRuntimeContext] = {}

    def get_context(self, site_id: str) -> SpiderRuntimeContext:
        ctx = self._contexts.get(site_id)
        if ctx is not None:
            return ctx
        strategy = get_crawl_strategy(site_id)
        ctx = SpiderRuntimeContext(
            site_id=site_id,
            proxy_level=strategy.proxy_level,
            max_concurrent_requests=strategy.max_concurrency,
        )
        self._contexts[site_id] = ctx
        return ctx

    def clear(self) -> None:
        self._contexts.clear()

