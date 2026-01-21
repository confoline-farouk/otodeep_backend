import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()


def send_password_reset_email(email: str, reset_token: str, is_provider: bool = False) -> bool:
    """
    Send a password reset email to the user or provider.
    
    Args:
        email: Recipient email address
        reset_token: The reset token to include in the link
        is_provider: If True, generates link for provider reset, otherwise for user reset
        
    Returns:
        True if email was sent successfully, False otherwise
    """
    # Get SMTP configuration from environment variables
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_from_email = os.getenv("SMTP_FROM_EMAIL", smtp_user)
    frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
    expiry_minutes = int(os.getenv("RESET_TOKEN_EXPIRY_MINUTES", "15"))
    
    if not all([smtp_host, smtp_user, smtp_password]):
        raise ValueError("SMTP configuration is incomplete. Please check your .env file.")
    
    # Build reset link - ensure proper URL format
    frontend_url = frontend_url.rstrip('/')  # Remove trailing slash if present
    reset_path = "/provider-reset-password" if is_provider else "/reset-password"
    reset_link = f"{frontend_url}{reset_path}?token={reset_token}"
    
    # Create email message
    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Password Reset Request"
    msg["From"] = smtp_from_email
    msg["To"] = email
    
    # Create HTML email body
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .container {{
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }}
            .button {{
                display: inline-block;
                padding: 14px 28px;
                background-color: #007bff;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                margin: 20px 0;
                font-weight: bold;
                font-size: 16px;
            }}
            .button:hover {{
                background-color: #0056b3;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>Password Reset Request</h2>
            <p>Hello,</p>
            <p>You have requested to reset your password. Click the button below to proceed:</p>
            <p style="text-align: center;">
                <a href="{reset_link}" class="button" target="_blank" rel="noopener noreferrer" style="text-decoration: none; color: white;">Reset My Password</a>
            </p>
            <p><strong>This link will expire in {expiry_minutes} minute{"s" if expiry_minutes != 1 else ""}.</strong></p>
            <p>If you did not request this password reset, please ignore this email.</p>
            <p>Best regards,<br>The Otodeep Team</p>
        </div>
    </body>
    </html>
    """
    
    # Create plain text email body
    text_body = f"""
    Password Reset Request
    
    Hello,
    
    You have requested to reset your password. Use the link below to proceed:
    
    {reset_link}
    
    This link will expire in {expiry_minutes} minute{"s" if expiry_minutes != 1 else ""}.
    
    If you did not request this password reset, please ignore this email.
    
    Best regards,
    The Otodeep Team
    """
    
    # Attach both versions
    msg.attach(MIMEText(text_body, "plain"))
    msg.attach(MIMEText(html_body, "html"))
    
    try:
        # Connect to SMTP server and send email
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
