import secrets

from fastapi import Header, HTTPException, Request

from app.config import get_admin_password
from app.ratelimit import admin_fail_limiter


def require_admin(
    request: Request, x_admin_password: str | None = Header(default=None)
) -> None:
    """Admin password na thakle, vul hole, ba beshi vul korle request thamay."""
    expected = get_admin_password()
    if not expected:
        # password set-i nei, tai keu-i dhukte parbe na (khola rekhe dei na)
        raise HTTPException(503, "Admin password is not configured on the server.")

    client = request.client.host if request.client else "unknown"
    if admin_fail_limiter.is_blocked(client):
        raise HTTPException(
            429,
            "Too many wrong password attempts. Please try again in a few minutes.",
            headers={"Retry-After": "300"},
        )

    given = x_admin_password or ""
    if not secrets.compare_digest(given.encode(), expected.encode()):
        admin_fail_limiter.record(client)
        raise HTTPException(401, "Invalid or missing admin password.")

    admin_fail_limiter.reset(client)