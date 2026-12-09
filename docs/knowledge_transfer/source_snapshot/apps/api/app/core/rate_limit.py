"""Redis-backed rate limiter with safe in-process fallback when Redis is unreachable."""

from __future__ import annotations

import threading
import time
from collections import defaultdict

import redis

from platform_shared.config import get_settings


class RateLimiter:
    def __init__(self):
        self._lock = threading.Lock()
        self._local_buckets: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str, limit: int, window_seconds: int) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds)."""
        try:
            client = redis.from_url(get_settings().redis_url, socket_connect_timeout=0.5, socket_timeout=0.5)
            pipe = client.pipeline()
            rkey = f"rl:{key}"
            pipe.incr(rkey)
            pipe.ttl(rkey)
            count, ttl = pipe.execute()
            if ttl == -1:
                client.expire(rkey, window_seconds)
                ttl = window_seconds
            if int(count) > limit:
                return False, max(1, int(ttl))
            return True, 0
        except Exception:
            now = time.monotonic()
            with self._lock:
                recent = [t for t in self._local_buckets[key] if t > now - window_seconds]
                self._local_buckets[key] = recent
                if len(recent) >= limit:
                    retry_after = max(1, int(window_seconds - (now - recent[0])))
                    return False, retry_after
                recent.append(now)
                return True, 0


rate_limiter = RateLimiter()
