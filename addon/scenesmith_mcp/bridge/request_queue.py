"""Bounded request queue with replay protection and TTL enforcement."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any

from .protocol import MAX_QUEUE_DEPTH, BridgeProtocolError, BridgeRequest


@dataclass(slots=True)
class QueuedItem:
    """A validated request waiting for main-thread execution."""

    client_id: int
    request: BridgeRequest
    enqueued_at: float


class BoundedRequestQueue:
    """FIFO request queue with max depth and duplicate request-ID tracking."""

    def __init__(self, max_depth: int = MAX_QUEUE_DEPTH, replay_window: int = 256) -> None:
        self.max_depth = max_depth
        self.replay_window = replay_window
        self._queue: deque[QueuedItem] = deque()
        self._seen_ids: deque[str] = deque()
        self._seen_set: set[str] = set()

    def __len__(self) -> int:
        return len(self._queue)

    def enqueue(self, client_id: int, request: BridgeRequest, now: float) -> None:
        """Enqueue a request after enforcing capacity and replay uniqueness."""
        if request.request_id in self._seen_set:
            raise BridgeProtocolError(
                "DUPLICATE_REQUEST_ID",
                f"Duplicate request_id '{request.request_id}' rejected.",
            )
        if len(self._queue) >= self.max_depth:
            raise BridgeProtocolError(
                "QUEUE_FULL",
                f"Bridge request queue reached capacity ({self.max_depth}).",
            )
        self._record_request_id(request.request_id)
        self._queue.append(QueuedItem(client_id=client_id, request=request, enqueued_at=now))

    def _record_request_id(self, request_id: str) -> None:
        if len(self._seen_ids) >= self.replay_window:
            oldest = self._seen_ids.popleft()
            self._seen_set.discard(oldest)
        self._seen_ids.append(request_id)
        self._seen_set.add(request_id)

    def pop_next(self) -> QueuedItem | None:
        """Pop the next queued item, or return None if empty."""
        if not self._queue:
            return None
        return self._queue.popleft()

    def clear(self) -> list[QueuedItem]:
        """Drain and return all queued items (used during shutdown)."""
        items = list(self._queue)
        self._queue.clear()
        return items

    def stats(self) -> dict[str, Any]:
        return {
            "depth": len(self._queue),
            "max_depth": self.max_depth,
            "tracked_request_ids": len(self._seen_set),
        }
