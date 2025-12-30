from crawler.services.proxy_metrics import ProxyMetrics
from crawler.proxy.proxy_manager import ProxyManager
import time
import requests


class ProxyMiddleware:
    def __init__(self):
        self.proxy_manager = ProxyManager()
        self.metrics = ProxyMetrics()

    def process_request(self, request, spider):
        meta = getattr(request, "meta", None)
        if not isinstance(meta, dict):
            return
        level = meta.get("proxy_level")
        if level is None:
            return
        site_id = getattr(spider, "site_id", None)
        data = self.proxy_manager.get_proxy(site_id, level)
        if data is not None and isinstance(data, dict):
            proxy_url = data.get("proxy")
            meta["proxy"] = proxy_url
            meta["proxy_cost"] = data.get("cost", 0.0)
            self.metrics.record_use(proxy_url)
            proxy_data = data
            spider.logger.info(f"🟢 [Middleware] Attached Proxy: {proxy_data['proxy']} | Cost: {proxy_data.get('cost')}")
        else:
            spider.logger.warning("🔴 [Middleware] No proxy available from ProxyManager. Using Direct Connection.")

    def process_response(self, request, response, spider):
        try:
            status = getattr(response, "status", None)
        except Exception:
            return response
        if status in {403, 429}:
            meta = getattr(request, "meta", {})
            level = meta.get("proxy_level")
            proxy_url = meta.get("proxy")
            cost = float(meta.get("proxy_cost", 0.0))
            site_id = getattr(spider, "site_id", None)
            if level and proxy_url and site_id:
                self.proxy_manager.report_proxy_result(site_id, success=False, cost=cost)
                self.metrics.record_failure(proxy_url)
        elif status is not None:
            meta = getattr(request, "meta", {})
            proxy_url = meta.get("proxy")
            cost = float(meta.get("proxy_cost", 0.0))
            site_id = getattr(spider, "site_id", None)
            if proxy_url and site_id:
                self.proxy_manager.report_proxy_result(site_id, success=True, cost=cost)
                self.metrics.record_success(proxy_url)
        return response

    def process_exception(self, request, exception, spider):
        meta = getattr(request, "meta", {})
        level = meta.get("proxy_level")
        proxy_url = meta.get("proxy")
        cost = float(meta.get("proxy_cost", 0.0))
        site_id = getattr(spider, "site_id", None)
        is_network_error = isinstance(exception, (TimeoutError, ConnectionError)) or (
            getattr(exception.__class__, "__module__", "").startswith("twisted")
        )
        if is_network_error and level and proxy_url and site_id:
            self.proxy_manager.report_proxy_result(site_id, success=False, cost=cost)
            self.metrics.record_failure(proxy_url)
        return None


class DynamicProxyMiddleware:
    API_URL = "http://58ip.top/api/get?token=2d0cc6f0047a0075bead303f8ad6ca&number=20&type=http,https,socket4,socket5&format=1"
    REFRESH_INTERVAL = 30.0

    def __init__(self):
        self.proxy_pool = []
        self.last_fetch = 0.0

    def fetch_proxies(self):
        now = time.time()
        if self.proxy_pool and (now - self.last_fetch) < self.REFRESH_INTERVAL:
            return
        try:
            resp = requests.get(self.API_URL, timeout=5)
            text = resp.text or ""
            lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
            ips = [ln for ln in lines if ":" in ln]
            if ips:
                self.proxy_pool = ips
            self.last_fetch = now
        except Exception:
            pass

    def process_request(self, request, spider):
        if not self.proxy_pool:
            self.fetch_proxies()
        if not self.proxy_pool:
            return
        ip_port = self.proxy_pool.pop(0)
        request.meta["proxy"] = f"http://{ip_port}"
