from __future__ import annotations

import asyncio
from random import random

from infinitrade.config import TradingConfig
from infinitrade.event_bus import EventBus
from infinitrade.events import BookEvent, PriceEvent, utc_now
from infinitrade.feature_engine import FeatureEngine
from infinitrade.inference import InferenceService
from infinitrade.market_selector import MarketSelector
from infinitrade.risk import RiskManager
from infinitrade.strategy import StrategyEngine


async def run_simulation(ticks: int = 30) -> None:
    config = TradingConfig()
    bus = EventBus()
    selector = MarketSelector()
    features = FeatureEngine()
    inference = InferenceService()
    strategy = StrategyEngine(config)
    risk = RiskManager(config)

    market = selector.current()
    pm_book_queue = bus.subscribe("pm_book_events")
    btc_trade_queue = bus.subscribe("btc_trade_events")

    last_pm_book: BookEvent | None = None
    reference_price: float | None = None

    for i in range(ticks):
        btc_price = 100_000 + (i * 2) + (random() - 0.5) * 20
        btc_event = PriceEvent(
            source="binance",
            exchange_timestamp=utc_now(),
            local_receive_timestamp=utc_now(),
            symbol="BTCUSDT",
            price=btc_price,
        )
        await bus.publish("btc_trade_events", btc_event)

        pm_mid = 0.5 + (random() - 0.5) * 0.08
        spread = 0.02
        last_pm_book = BookEvent(
            source="polymarket",
            exchange_timestamp=utc_now(),
            local_receive_timestamp=utc_now(),
            venue="polymarket",
            symbol=market.market_id,
            bid=max(pm_mid - spread / 2, 0.01),
            ask=min(pm_mid + spread / 2, 0.99),
            bid_size=500 + random() * 300,
            ask_size=500 + random() * 300,
        )
        await bus.publish("pm_book_events", last_pm_book)
        reference_price = btc_price + (random() - 0.5) * 10

        while not btc_trade_queue.empty():
            features.on_btc_trade(await btc_trade_queue.get())
        while not pm_book_queue.empty():
            last_pm_book = await pm_book_queue.get()

        fv = features.build(market.market_id, last_pm_book, reference_price)
        pred = inference.predict(fv)
        decision = strategy.decide(pred, up_ask=last_pm_book.ask, down_ask=1 - last_pm_book.bid)

        if decision and risk.allow_order(decision.side, decision.size):
            risk.on_fill(decision.side, decision.size)
            print(f"tick={i:02d} {decision.side} size={decision.size:.1f} edge={decision.edge:.4f} p_up={pred.p_up:.3f}")
        else:
            print(f"tick={i:02d} NO_TRADE p_up={pred.p_up:.3f}")

        await asyncio.sleep(0.02)


def main() -> None:
    asyncio.run(run_simulation())


if __name__ == "__main__":
    main()
