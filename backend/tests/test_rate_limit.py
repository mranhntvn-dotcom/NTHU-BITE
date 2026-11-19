import unittest
from concurrent.futures import ThreadPoolExecutor

from app.core.rate_limit import AuthLimiter, RateLimitExceeded


class RateLimitTests(unittest.TestCase):
    def test_ten_attempts_and_rolling_window(self):
        now = [100.0]
        limiter = AuthLimiter(clock=lambda: now[0])
        for _ in range(10):
            limiter.check("synthetic-client")
        with self.assertRaises(RateLimitExceeded):
            limiter.check("synthetic-client")
        now[0] = 159.99
        with self.assertRaises(RateLimitExceeded):
            limiter.check("synthetic-client")
        now[0] = 160.0
        limiter.check("synthetic-client")

    def test_clients_are_independent(self):
        limiter = AuthLimiter(limit=1)
        limiter.check("a")
        limiter.check("b")
        with self.assertRaises(RateLimitExceeded):
            limiter.check("a")

    def test_key_capacity_is_bounded_and_old_keys_expire(self):
        now = [100.0]
        limiter = AuthLimiter(maximum_keys=2, clock=lambda: now[0])
        limiter.check("a")
        limiter.check("b")
        with self.assertRaises(RateLimitExceeded):
            limiter.check("c")
        now[0] = 160.0
        limiter.check("c")
        self.assertEqual(set(limiter.attempts), {"c"})

    def test_concurrent_requests_cannot_exceed_limit(self):
        limiter = AuthLimiter(clock=lambda: 100.0)

        def attempt(_):
            try:
                limiter.check("same-client")
                return True
            except RateLimitExceeded:
                return False

        with ThreadPoolExecutor(max_workers=16) as pool:
            self.assertEqual(sum(pool.map(attempt, range(100))), 10)


if __name__ == "__main__":
    unittest.main()
