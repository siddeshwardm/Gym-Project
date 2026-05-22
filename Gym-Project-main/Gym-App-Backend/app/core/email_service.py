"""
Email service for sending password reset tokens and other notifications
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional


class EmailService:
    """Service for sending emails"""
    
    @classmethod
    def send_password_reset_email(
        cls,
        recipient_email: str,
        reset_token: str,
        recipient_name: Optional[str] = None
    ) -> bool:
        """
        Send password reset email to user
        
        Args:
            recipient_email: Email address of the user
            reset_token: One-time password reset token
            recipient_name: Name of the recipient (optional)
        
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        # Get configuration from environment
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        sender_email = os.getenv("SENDER_EMAIL", "").strip()
        sender_password = os.getenv("SENDER_PASSWORD", "").strip()
        sender_name = os.getenv("SENDER_NAME", "Gym Management")
        
        # If no credentials, skip email (development mode)
        if not sender_email or not sender_password:
            print(f"[EMAIL SERVICE] No credentials configured. Skipping email to {recipient_email}")
            return True
        
        try:
            recipient = recipient_name or "User"
            subject = "Password Reset Request - Gym Management"
            
            # Create HTML email body
            html_body = f"""<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 8px; margin-bottom: 20px;">
            <h1 style="color: white; margin: 0;">Gym Management</h1>
        </div>
        
        <h2>Password Reset Request</h2>
        <p>Hi {recipient},</p>
        
        <p>We received a request to reset your password. Use the code below to reset your password:</p>
        
        <div style="background: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0; text-align: center;">
            <p style="font-size: 28px; font-weight: bold; letter-spacing: 3px; margin: 0; font-family: monospace; color: #667eea;">{reset_token}</p>
        </div>
        
        <p><strong>Important:</strong></p>
        <ul>
            <li>This code will expire in 30 minutes</li>
            <li>If you didn't request this, please ignore this email</li>
            <li>Never share this code with anyone</li>
        </ul>
        
        <p>If you're having trouble, you can also reset your password by visiting our login page and clicking "Forgot Password?"</p>
        
        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
        
        <p style="font-size: 12px; color: #999;">
            © 2024 Gym Management. All rights reserved.<br>
            This is an automated email. Please do not reply directly.
        </p>
    </div>
</body>
</html>"""
            
            # Create plain text version
            text_body = f"""Password Reset Request

Hi {recipient},

We received a request to reset your password. Use this code to reset your password:

{reset_token}

This code will expire in 30 minutes.

Important:
- If you didn't request this, please ignore this email
- Never share this code with anyone

---
© 2024 Gym Management. All rights reserved."""
            
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{sender_name} <{sender_email}>"
            message["To"] = recipient_email
            
            # Attach both versions
            message.attach(MIMEText(text_body, "plain"))
            message.attach(MIMEText(html_body, "html"))
            
            # Send email
            print(f"[EMAIL SERVICE] Connecting to {smtp_server}:{smtp_port}")
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                print(f"[EMAIL SERVICE] Logging in as {sender_email}")
                server.login(sender_email, sender_password)
                print(f"[EMAIL SERVICE] Sending email to {recipient_email}")
                server.send_message(message)
            
            print(f"[EMAIL SERVICE] ✅ Email successfully sent to {recipient_email}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"[EMAIL SERVICE] ❌ Authentication failed: {str(e)}")
            print(f"[EMAIL SERVICE] Check SENDER_EMAIL and SENDER_PASSWORD in .env")
            return False
        except smtplib.SMTPException as e:
            print(f"[EMAIL SERVICE] ❌ SMTP error: {str(e)}")
            return False
        except Exception as e:
            print(f"[EMAIL SERVICE] ❌ Error sending email to {recipient_email}: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    @classmethod
    def send_welcome_email(
        cls,
        recipient_email: str,
        recipient_name: str
    ) -> bool:
        """
        Send welcome email to new user
        
        Args:
            recipient_email: Email address of the user
            recipient_name: Name of the recipient
        
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        # Get configuration from environment
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        sender_email = os.getenv("SENDER_EMAIL", "").strip()
        sender_password = os.getenv("SENDER_PASSWORD", "").strip()
        sender_name = os.getenv("SENDER_NAME", "Gym Management")
        
        if not sender_email or not sender_password:
            print(f"[EMAIL SERVICE] No credentials configured. Skipping welcome email to {recipient_email}")
            return True
        
        try:
            subject = "Welcome to Gym Management"
            
            html_body = f"""<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 8px; margin-bottom: 20px;">
            <h1 style="color: white; margin: 0;">Gym Management</h1>
        </div>
        
        <h2>Welcome to Gym Management!</h2>
        <p>Hi {recipient_name},</p>
        
        <p>Thank you for signing up! We're excited to have you join our fitness community.</p>
        
        <p>Your account is now active, and you can start tracking your fitness journey right away.</p>
        
        <p><strong>Next Steps:</strong></p>
        <ul>
            <li>Complete your profile</li>
            <li>Set your fitness goals</li>
            <li>Connect with a trainer</li>
            <li>Start your workout routine</li>
        </ul>
        
        <p>If you have any questions, feel free to reach out to our support team.</p>
        
        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
        
        <p style="font-size: 12px; color: #999;">
            © 2024 Gym Management. All rights reserved.<br>
            This is an automated email. Please do not reply directly.
        </p>
    </div>
</body>
</html>"""
            
            text_body = f"""Welcome to Gym Management!

Hi {recipient_name},

Thank you for signing up! We're excited to have you join our fitness community.

Your account is now active, and you can start tracking your fitness journey right away.

---
© 2024 Gym Management. All rights reserved."""
            
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = f"{sender_name} <{sender_email}>"
            message["To"] = recipient_email
            
            message.attach(MIMEText(text_body, "plain"))
            message.attach(MIMEText(html_body, "html"))
            
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(sender_email, sender_password)
                server.send_message(message)
            
            print(f"[EMAIL SERVICE] ✅ Welcome email sent to {recipient_email}")
            return True
            
        except Exception as e:
            print(f"[EMAIL SERVICE] ❌ Error sending welcome email to {recipient_email}: {str(e)}")
            return False
