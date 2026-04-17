"""Simple async rate limiter per source."""

import asyncio
import time
from collections import defaultdict


class RateLimiter:
    """Token-bucket-style rate limiter.

    Args:
        max_calls: Maximum number of calls allowed in the window.
        window_seconds: Time window in seconds.
    """

    def __init__(self, max_calls: int, window_seconds: float):
        self.max_calls = max_calls
        self.window = window_seconds
        self._timestamps: list[float] = []
        self._lock = asyncio.Lock()

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            # Remove timestamps outside the window
            self._timestamps = [t for t in self._timestamps if now - t < self.window]
            if len(self._timestamps) >= self.max_calls:
                wait_time = self.window - (now - self._timestamps[0])
                if wait_time > 0:
                    await asyncio.sleep(wait_time)
            self._timestamps.append(time.monotonic())


# Pre-configured limiters per source
_limiters: dict[str, RateLimiter] = {}


def get_limiter(source: str) -> RateLimiter:
    if source not in _limiters:
        if source == "arxiv":
            _limiters[source] = RateLimiter(max_calls=3, window_seconds=1.0)
        elif source == "semantic_scholar":
            _limiters[source] = RateLimiter(max_calls=10, window_seconds=5.0)
        else:
            _limiters[source] = RateLimiter(max_calls=10, window_seconds=5.0)
    return _limiters[source]
