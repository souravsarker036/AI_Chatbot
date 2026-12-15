import time
from collections import deque


class RateLimiter:
    """Prottek key (jemon IP) er jonno 'window_seconds' er modhye
    sorbocho 'limit' ta hit allow kore. Memory te thake, server restart e reset."""

    def __init__(self, limit: int, window_seconds: float, clock=time.monotonic):
        self.limit = limit
        self.window = window_seconds
        self.clock = clock
        self._hits: dict[str, deque] = {}

    def _prune(self, key: str):
        """Purono hit muche, baki thakle tader deque dey."""
        hits = self._hits.get(key)
        if hits is None:
            return None
        now = self.clock()
        while hits and now - hits[0] >= self.window:
            hits.popleft()
        if not hits:
            del self._hits[key]
            return None
        return hits

    def is_blocked(self, key: str) -> bool:
        hits = self._prune(key)
        return hits is not None and len(hits) >= self.limit

    def record(self, key: str) -> None:
        self._prune(key)
        self._hits.setdefault(key, deque()).append(self.clock())

    def allow(self, key: str) -> bool:
        """Block na hole hit gone ar true dey, noile false."""
        if self.is_blocked(key):
            return False
        self.record(key)
        return True

    def reset(self, key: str) -> None:
        self._hits.pop(key, None)

    def clear(self) -> None:
        self._hits.clear()


# chat: minute e 20 ta request
chat_limiter = RateLimiter(limit=20, window_seconds=60)
# admin password: 5 bar vul hole 5 minute bondho
admin_fail_limiter = RateLimiter(limit=5, window_seconds=300)