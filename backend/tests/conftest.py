import pytest


@pytest.fixture(autouse=True)
def fresh_rate_limiters():
    from app.ratelimit import admin_fail_limiter, chat_limiter

    chat_limiter.clear()
    admin_fail_limiter.clear()
    yield