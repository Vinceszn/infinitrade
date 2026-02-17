from collections import deque
from dataclasses import dataclass, field

from infinitrade.events import BookEvent, FeatureVector, PriceEvent, utc_now


@dataclass(slots=True)
class RollingState:
    btc_prices: deque[float] = field(default_factory=lambda: deque(maxlen=60))


class FeatureEngine:
    def __init__(self) -> None:
        self.state = RollingState()

    def on_btc_trade(self, event: PriceEvent) -> None:
        self.state.btc_prices.append(event.price)

    def build(self, market_id: str, pm_book: BookEvent | None, ref_price: float | None) -> FeatureVector:
        prices = self.state.btc_prices
        ret_10 = 0.0
        vol_10 = 0.0
        if len(prices) >= 10:
            ret_10 = (prices[-1] / prices[-10]) - 1.0
            mean = sum(list(prices)[-10:]) / 10.0
            vol_10 = sum((p - mean) ** 2 for p in list(prices)[-10:]) / 10.0

        spread = 0.0
        imbalance = 0.0
        basis = 0.0
        if pm_book is not None:
            spread = max(pm_book.ask - pm_book.bid, 0.0)
            denom = pm_book.bid_size + pm_book.ask_size
            imbalance = (pm_book.bid_size - pm_book.ask_size) / denom if denom > 0 else 0.0
        if ref_price is not None and len(prices) > 0:
            basis = (prices[-1] - ref_price) / ref_price if ref_price > 0 else 0.0

        return FeatureVector(
            market_id=market_id,
            timestamp=utc_now(),
            values={
                "btc_ret_10": ret_10,
                "btc_vol_10": vol_10,
                "pm_spread": spread,
                "pm_imbalance": imbalance,
                "basis_ref": basis,
            },
        )
