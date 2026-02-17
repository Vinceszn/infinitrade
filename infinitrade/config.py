from dataclasses import dataclass


@dataclass(slots=True)
class TradingConfig:
    edge_threshold: float = 0.03
    taker_fee_bps: float = 10.0
    slippage_bps: float = 5.0
    base_order_size: float = 10.0
    max_order_size: float = 25.0
    max_position_per_market: float = 100.0
    max_orders_per_minute: int = 30
