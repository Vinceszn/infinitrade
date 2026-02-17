from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass(slots=True)
class ActiveMarket:
    market_id: str
    up_token_id: str
    down_token_id: str
    start_time: datetime
    end_time: datetime


class MarketSelector:
    """Placeholder market selector for current BTC interval market."""

    def current(self) -> ActiveMarket:
        now = datetime.now(tz=timezone.utc)
        rounded = now - timedelta(minutes=now.minute % 5, seconds=now.second, microseconds=now.microsecond)
        end = rounded + timedelta(minutes=5)
        market_id = f"btc-{rounded.strftime('%Y%m%d-%H%M')}"
        return ActiveMarket(
            market_id=market_id,
            up_token_id=f"{market_id}-up",
            down_token_id=f"{market_id}-down",
            start_time=rounded,
            end_time=end,
        )
