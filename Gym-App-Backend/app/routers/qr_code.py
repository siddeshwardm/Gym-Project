from fastapi import APIRouter, Depends, HTTPException, status
from app.models import User
from app.schemas import QRCodeResponse
from app.utils.dependencies import require_role
from app.services.qr_code_service import qr_code_service
from app.core.database import get_database

router = APIRouter(prefix="/qr-code", tags=["QR Code"])


@router.post("/generate", response_model=QRCodeResponse)
async def generate_qr_code(
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """
    Admin generates a NEW QR code for attendance logging
    This deactivates any previous QR codes
    The new QR code remains valid until admin generates another one
    Display this QR code at gym entrance for members to scan
    """
    qr_data = await qr_code_service.generate_attendance_qr(db)

    return QRCodeResponse(
        qr_code_data=qr_data["qr_code_data"],
        qr_token=qr_data["qr_token"],
        created_at=qr_data["created_at"],
        is_permanent=qr_data["is_permanent"]
    )


@router.get("/current", response_model=QRCodeResponse)
async def get_current_qr_code(
    current_user: User = Depends(require_role("admin")),
    db=Depends(get_database)
):
    """
    Admin retrieves the CURRENT active QR code
    Returns the existing QR code if one is active
    If no QR code exists, admin must call /generate to create one
    """
    qr_data = await qr_code_service.get_current_qr(db)

    if not qr_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active QR code found. Please generate a new QR code using /qr-code/generate endpoint."
        )

    return QRCodeResponse(
        qr_code_data=qr_data["qr_code_data"],
        qr_token=qr_data["qr_token"],
        created_at=qr_data["created_at"],
        is_permanent=qr_data["is_permanent"]
    )
