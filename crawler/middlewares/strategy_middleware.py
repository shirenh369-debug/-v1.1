class StrategyMiddleware:
    def process_request(self, request, spider):
        if not hasattr(spider, "crawl_strategy"):
            return
        strategy = spider.crawl_strategy
        if strategy is None:
            return
        if "proxy_level" not in request.meta or request.meta.get("proxy_level") is None:
            request.meta["proxy_level"] = strategy.proxy_level
