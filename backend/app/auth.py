import secrets

from fastapi import Header, HTTPException

from app.config import get_admin_password


def require_admin(x_admin_password: str | None = Header(default=None)) -> None:
    """Admin password na thakle ba vul hole request thamay."""
    expected = get_admin_password()
    if not expected:
        # password set-i nei, tai keu-i dhukte parbe na (khola rekhe dei na)
        raise HTTPException(503, "Admin password is not configured on the server.")

    given = x_admin_password or ""
    if not secrets.compare_digest(given.encode(), expected.encode()):
        raise HTTPException(401, "Invalid or missing admin password.")