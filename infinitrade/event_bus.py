from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Any


class EventBus:
    def __init__(self) -> None:
        self._topics: dict[str, list[asyncio.Queue[Any]]] = defaultdict(list)

    def subscribe(self, topic: str) -> asyncio.Queue[Any]:
        q: asyncio.Queue[Any] = asyncio.Queue(maxsize=10_000)
        self._topics[topic].append(q)
        return q

    async def publish(self, topic: str, event: Any) -> None:
        subscribers = self._topics.get(topic, [])
        for q in subscribers:
            await q.put(event)
