"""Bounded, process-local limiter for the single-server controlled local demo."""
import time
from collections import defaultdict, deque
from threading import Lock


class RateLimitExceeded(Exception):
    pass


class AuthLimiter:
    def __init__(self, limit=10, window=60, maximum_keys=10000, clock=time.monotonic):
        self.limit = limit
        self.window = window
        self.maximum_keys = maximum_keys
        self.clock = clock
        self.attempts: dict[str, deque[float]] = defaultdict(deque)
        self.lock = Lock()

    def check(self, key: str):
        with self.lock:
            now = self.clock()
            for old_key in list(self.attempts):
                if not self.attempts[old_key] or self.attempts[old_key][-1] <= now - self.window:
                    del self.attempts[old_key]
            if key not in self.attempts and len(self.attempts) >= self.maximum_keys:
                raise RateLimitExceeded
            attempts = self.attempts[key]
            while attempts and attempts[0] <= now - self.window:
                attempts.popleft()
            if len(attempts) >= self.limit:
                raise RateLimitExceeded
            attempts.append(now)


auth_limiter = AuthLimiter()
