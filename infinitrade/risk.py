from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from infinitrade.config import TradingConfig


@dataclass(slots=True)
class RiskState:
    position: float = 0.0
    orders_in_window: int = 0
    trading_enabled: bool = True
    window_started_at: datetime = field(default_factory=lambda: datetime.now(tz=timezone.utc))


class RiskManager:
    def __init__(self, config: TradingConfig) -> None:
        self.config = config
        self.state = RiskState()

    def _roll_window_if_needed(self, now: datetime | None = None) -> None:
        now = now or datetime.now(tz=timezone.utc)
        if now < self.state.window_started_at or now - self.state.window_started_at >= timedelta(minutes=1):
            self.state.window_started_at = now
            self.state.orders_in_window = 0

    def allow_order(self, side: str, size: float, now: datetime | None = None) -> bool:
        self._roll_window_if_needed(now)
        if not self.state.trading_enabled:
            return False
        if self.state.orders_in_window >= self.config.max_orders_per_minute:
            return False

        signed = size if side == "BUY_UP" else -size
        projected = self.state.position + signed
        if abs(projected) > self.config.max_position_per_market:
            return False
        return True

    def on_fill(self, side: str, size: float, now: datetime | None = None) -> None:
        self._roll_window_if_needed(now)
        self.state.orders_in_window += 1
        self.state.position += size if side == "BUY_UP" else -size
