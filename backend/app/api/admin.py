from fastapi import APIRouter, Depends

from app.auth import require_admin

router = APIRouter()


@router.post("/api/admin/check")
def check_admin(_=Depends(require_admin)):
    """Admin login er por password thik ki na jante React eta call korbe."""
    return {"ok": True}