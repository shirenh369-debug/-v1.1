import unittest
from unittest.mock import patch
from crawler.runtime.proxy_circuit_breaker import ProxyCircuitBreaker
from crawler.proxy.proxy_manager import ProxyManager


class TestProxyCircuitBreaker(unittest.TestCase):
    @patch("time.time", return_value=1000.0)
    def test_normal_flow(self, mock_time):
        cb = ProxyCircuitBreaker()
        for _ in range(10):
            cb.record_result(success=True, cost=0.5)
        self.assertTrue(cb.allow_request())

    @patch("time.time", return_value=1000.0)
    def test_trigger_failure(self, mock_time):
        cb = ProxyCircuitBreaker()
        for _ in range(15):
            cb.record_result(success=False, cost=0.5)
        self.assertFalse(cb.allow_request())

    @patch("time.time", return_value=1000.0)
    def test_trigger_cost(self, mock_time):
        cb = ProxyCircuitBreaker()
        for _ in range(5):
            cb.record_result(success=True, cost=2.0)
        self.assertFalse(cb.allow_request())

    def test_cooldown_reject(self):
        with patch("time.time", return_value=1000.0):
            cb = ProxyCircuitBreaker()
            for _ in range(15):
                cb.record_result(success=False, cost=0.5)
            self.assertFalse(cb.allow_request())
        with patch("time.time", return_value=1599.0):
            self.assertFalse(cb.allow_request())

    def test_cooldown_recover(self):
        with patch("time.time", return_value=1000.0):
            cb = ProxyCircuitBreaker()
            for _ in range(15):
                cb.record_result(success=False, cost=0.5)
            self.assertFalse(cb.allow_request())
        with patch("time.time", return_value=1601.0):
            self.assertTrue(cb.allow_request())

    @patch("crawler.runtime.runtime_manager.RuntimeManager.get_context")
    def test_manager_integration(self, mock_ctx):
        class MockCtx:
            def __init__(self, allow):
                from crawler.runtime.proxy_circuit_breaker import ProxyCircuitBreaker
                self.proxy_circuit_breaker = ProxyCircuitBreaker()
                self.proxy_circuit_breaker._is_open = not allow
                self.proxy_circuit_breaker._last_failure_time = 1000.0
        mock_ctx.return_value = MockCtx(allow=False)
        pm = ProxyManager()
        with patch("time.time", return_value=1000.0):
            res = pm.get_proxy("site_allow", "datacenter")
        self.assertIsNone(res)
        mock_ctx.return_value = MockCtx(allow=True)
        with patch("time.time", return_value=1000.0):
            res = pm.get_proxy("site_allow", "datacenter")
        self.assertIsNotNone(res)


if __name__ == "__main__":
    unittest.main()
