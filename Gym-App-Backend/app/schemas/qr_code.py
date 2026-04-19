from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class QRCodeResponse(BaseModel):
    qr_code_data: str  # Base64 encoded QR code image
    qr_token: str  # Token embedded in QR code
    created_at: datetime
    is_permanent: bool  # QR code is permanent until admin generates new one


class QRScanRequest(BaseModel):
    qr_token: str  # Token scanned from QR code


class QRScanResponse(BaseModel):
    message: str
    attendance_id: str
    member_id: str
    timestamp: datetime
