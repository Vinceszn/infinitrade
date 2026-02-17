from dataclasses import dataclass

from infinitrade.config import TradingConfig
from infinitrade.events import InferenceResult


@dataclass(slots=True)
class Decision:
    side: str
    size: float
    edge: float


class StrategyEngine:
    def __init__(self, config: TradingConfig) -> None:
        self.config = config

    def decide(self, inference: InferenceResult, up_ask: float, down_ask: float) -> Decision | None:
        p_up = inference.p_up
        p_down = 1.0 - p_up

        fee = self.config.taker_fee_bps / 10_000.0
        slippage = self.config.slippage_bps / 10_000.0
        total_cost = fee + slippage

        ev_up = p_up - up_ask - total_cost
        ev_down = p_down - down_ask - total_cost

        best_side = "BUY_UP" if ev_up >= ev_down else "BUY_DOWN"
        best_edge = max(ev_up, ev_down)
        if best_edge < self.config.edge_threshold:
            return None

        edge_ratio = max(1.0, best_edge / self.config.edge_threshold)
        size = min(self.config.max_order_size, self.config.base_order_size * edge_ratio)
        return Decision(side=best_side, size=size, edge=best_edge)
