from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


def utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


@dataclass(slots=True)
class BaseEvent:
    source: str
    exchange_timestamp: datetime | None
    local_receive_timestamp: datetime


@dataclass(slots=True)
class PriceEvent(BaseEvent):
    symbol: str
    price: float


@dataclass(slots=True)
class BookEvent(BaseEvent):
    venue: str
    symbol: str
    bid: float
    ask: float
    bid_size: float
    ask_size: float


@dataclass(slots=True)
class FeatureVector:
    market_id: str
    timestamp: datetime
    values: dict[str, float]


@dataclass(slots=True)
class InferenceResult:
    market_id: str
    timestamp: datetime
    p_up: float
    metadata: dict[str, Any]
