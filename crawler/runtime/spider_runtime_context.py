from dataclasses import dataclass, field
from crawler.runtime.proxy_circuit_breaker import ProxyCircuitBreaker
from crawler.runtime.rate_controller import RateController


@dataclass
class SpiderRuntimeContext:
    site_id: str
    proxy_level: str
    max_concurrent_requests: int
    request_count: int = 0
    failure_count: int = 0
    proxy_circuit_breaker: ProxyCircuitBreaker = field(default_factory=ProxyCircuitBreaker)
    rate_controller: RateController = field(default_factory=RateController)
