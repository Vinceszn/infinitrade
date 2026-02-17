from datetime import datetime, timedelta, timezone
import unittest

from infinitrade.config import TradingConfig
from infinitrade.events import InferenceResult
from infinitrade.risk import RiskManager
from infinitrade.strategy import StrategyEngine


class StrategyTests(unittest.TestCase):
    def test_no_trade_when_edge_below_threshold(self) -> None:
        cfg = TradingConfig(edge_threshold=0.05)
        s = StrategyEngine(cfg)
        pred = InferenceResult(market_id="m", timestamp=datetime.now(tz=timezone.utc), p_up=0.52, metadata={})
        decision = s.decide(pred, up_ask=0.50, down_ask=0.50)
        self.assertIsNone(decision)

    def test_size_scales_with_edge_and_is_capped(self) -> None:
        cfg = TradingConfig(edge_threshold=0.01, base_order_size=10.0, max_order_size=25.0)
        s = StrategyEngine(cfg)
        pred = InferenceResult(market_id="m", timestamp=datetime.now(tz=timezone.utc), p_up=0.90, metadata={})
        decision = s.decide(pred, up_ask=0.30, down_ask=0.70)
        self.assertIsNotNone(decision)
        assert decision is not None
        self.assertEqual(decision.side, "BUY_UP")
        self.assertLessEqual(decision.size, 25.0)
        self.assertGreater(decision.size, 10.0)


class RiskTests(unittest.TestCase):
    def test_order_limit_resets_after_one_minute(self) -> None:
        cfg = TradingConfig(max_orders_per_minute=1)
        r = RiskManager(cfg)
        t0 = datetime(2025, 1, 1, tzinfo=timezone.utc)

        self.assertTrue(r.allow_order("BUY_UP", 1.0, now=t0))
        r.on_fill("BUY_UP", 1.0, now=t0)
        self.assertFalse(r.allow_order("BUY_UP", 1.0, now=t0 + timedelta(seconds=30)))
        self.assertTrue(r.allow_order("BUY_UP", 1.0, now=t0 + timedelta(seconds=61)))

    def test_position_limit_blocks_oversized_order(self) -> None:
        cfg = TradingConfig(max_position_per_market=5.0)
        r = RiskManager(cfg)
        self.assertTrue(r.allow_order("BUY_UP", 5.0))
        r.on_fill("BUY_UP", 5.0)
        self.assertFalse(r.allow_order("BUY_UP", 1.0))


if __name__ == "__main__":
    unittest.main()
