from app.ratelimit import RateLimiter


class Clock:
    """Nokol ghori, jate test e asol shomoy opekkha korte na hoy."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def test_limit_porjonto_allow_tarpor_block():
    limiter = RateLimiter(3, 60, clock=Clock())

    assert [limiter.allow("a") for _ in range(4)] == [True, True, True, False]


def test_shomoy_shesh_hole_abar_allow():
    clock = Clock()
    limiter = RateLimiter(2, 60, clock=clock)
    limiter.allow("a")
    limiter.allow("a")
    assert limiter.allow("a") is False

    clock.now = 61

    assert limiter.allow("a") is True


def test_alada_key_alada_hishab():
    limiter = RateLimiter(1, 60, clock=Clock())

    assert limiter.allow("a") is True
    assert limiter.allow("b") is True
    assert limiter.allow("a") is False


def test_is_blocked_dekhle_hit_gona_hoy_na():
    limiter = RateLimiter(2, 60, clock=Clock())

    for _ in range(5):
        assert limiter.is_blocked("a") is False

    limiter.record("a")
    limiter.record("a")
    assert limiter.is_blocked("a") is True


def test_reset_korle_abar_khola():
    limiter = RateLimiter(1, 60, clock=Clock())
    limiter.record("a")
    assert limiter.is_blocked("a") is True

    limiter.reset("a")

    assert limiter.is_blocked("a") is False