"""
QR Code Service for Attendance Management
Handles QR code generation and validation for gym attendance
"""
import qrcode
import io
import base64
import secrets
from datetime import datetime
from typing import Optional, Dict
from app.core.config import settings


class QRCodeService:
    """Service for generating and validating QR codes for attendance"""

    def generate_qr_token(self) -> Dict[str, any]:
        """
        Generate a permanent token for QR code
        Token remains valid until admin generates a new one
        Returns token string
        """
        # Generate a secure random token
        # Using secrets module for cryptographically strong random generation
        token_id = secrets.token_urlsafe(32)

        # Create a simple token structure without expiry
        token = f"GYM_CHECKIN_{token_id}"

        return {
            "token": token,
            "generated_at": datetime.utcnow()
        }

    def generate_qr_code_image(self, token: str) -> str:
        """
        Generate QR code image from token
        Returns base64 encoded PNG image
        """
        # Create QR code instance
        qr = qrcode.QRCode(
            version=1,  # Size of QR code (1 is smallest)
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )

        # Add token data to QR code
        qr.add_data(token)
        qr.make(fit=True)

        # Create image
        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        return f"data:image/png;base64,{img_base64}"

    async def validate_qr_token(self, token: str, db) -> bool:
        """
        Validate if QR token matches the current active token in database
        Returns True if valid, False otherwise
        """
        try:
            # Check if token format is correct
            if not token.startswith("GYM_CHECKIN_"):
                return False

            # Get current active QR code from database
            current_qr = await db.qr_codes.find_one({"is_active": True})

            if not current_qr:
                return False

            # Check if token matches the current active token
            return current_qr.get("qr_token") == token

        except Exception:
            return False

    async def generate_attendance_qr(self, db) -> Dict[str, any]:
        """
        Generate complete QR code for attendance and store in database
        Deactivates any previous QR codes
        Returns QR image and token data
        """
        # Generate token
        token_data = self.generate_qr_token()

        # Generate QR code image
        qr_image = self.generate_qr_code_image(token_data["token"])

        # Deactivate all previous QR codes
        await db.qr_codes.update_many(
            {"is_active": True},
            {"$set": {"is_active": False, "deactivated_at": datetime.utcnow()}}
        )

        # Store new QR code in database
        qr_record = {
            "qr_token": token_data["token"],
            "qr_code_data": qr_image,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "deactivated_at": None
        }

        await db.qr_codes.insert_one(qr_record)

        return {
            "qr_code_data": qr_image,
            "qr_token": token_data["token"],
            "created_at": token_data["generated_at"],
            "is_permanent": True
        }

    async def get_current_qr(self, db) -> Optional[Dict[str, any]]:
        """
        Get the current active QR code from database
        Returns None if no active QR code exists
        """
        current_qr = await db.qr_codes.find_one({"is_active": True})

        if not current_qr:
            return None

        return {
            "qr_code_data": current_qr["qr_code_data"],
            "qr_token": current_qr["qr_token"],
            "created_at": current_qr["created_at"],
            "is_permanent": True
        }


# Singleton instance
qr_code_service = QRCodeService()
