from crawler.services.proxy_pool import DatacenterProxyPool, ResidentialProxyPool


class ProxyProvider:
    def __init__(self):
        self.dc_pool = DatacenterProxyPool()
        self.res_pool = ResidentialProxyPool()

    def get_proxy(self, proxy_level: str) -> str | None:
        if proxy_level == "none":
            return None
        if proxy_level == "datacenter":
            return self.dc_pool.get_proxy()
        if proxy_level == "residential":
            return self.res_pool.get_proxy()
        return None
