import unittest
from crawler.runtime.rate_controller import RateController
from unittest.mock import MagicMock, patch
from crawler.proxy.proxy_manager import ProxyManager


class TestRateController(unittest.TestCase):
    def test_clean_state(self):
        rc = RateController()
        self.assertEqual(rc.get_delay(), 0.0)

    def test_tiers(self):
        rc = RateController()
        for _ in range(9):
            rc.record_result(success=True)
        rc.record_result(success=False)
        self.assertEqual(rc.get_delay(), 1.0)
        rc = RateController()
        for _ in range(6):
            rc.record_result(success=True)
        for _ in range(4):
            rc.record_result(success=False)
        self.assertEqual(rc.get_delay(), 3.0)
        rc = RateController()
        for _ in range(5):
            rc.record_result(success=False)
        for _ in range(5):
            rc.record_result(success=True)
        self.assertEqual(rc.get_delay(), 5.0)

    def test_sliding_window(self):
        rc = RateController()
        for _ in range(rc.WINDOW_SIZE):
            rc.record_result(success=False)
        self.assertEqual(rc.get_delay(), 5.0)
        for _ in range(rc.WINDOW_SIZE):
            rc.record_result(success=True)
        self.assertEqual(rc.get_delay(), 0.0)

    @patch("crawler.runtime.runtime_manager.RuntimeManager.get_context")
    def test_integration_manager_updates_controller(self, mock_ctx):
        class MockCtx:
            def __init__(self):
                from crawler.runtime.rate_controller import RateController
                self.rate_controller = RateController()
                from crawler.runtime.proxy_circuit_breaker import ProxyCircuitBreaker
                self.proxy_circuit_breaker = ProxyCircuitBreaker()
        ctx = MockCtx()
        mock_ctx.return_value = ctx
        pm = ProxyManager()
        pm.report_proxy_result("site_1", success=False, cost=1.0)
        self.assertEqual(ctx.rate_controller.get_delay(), 5.0)


if __name__ == "__main__":
    unittest.main()
