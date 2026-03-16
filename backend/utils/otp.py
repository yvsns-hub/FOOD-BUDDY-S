import random
import string
from datetime import datetime, timedelta

# Store OTPs in memory (for production, use Redis)
otp_storage = {}

def generate_otp(length=6):
    """Generate a random OTP"""
    return ''.join(random.choices(string.digits, k=length))

def store_otp(phone_or_email, otp, expiry_minutes=5):
    """Store OTP with expiry time"""
    otp_storage[phone_or_email] = {
        'otp': otp,
        'expires_at': datetime.utcnow() + timedelta(minutes=expiry_minutes),
        'attempts': 0
    }

def verify_otp(phone_or_email, otp):
    """Verify OTP and check expiry"""
    stored = otp_storage.get(phone_or_email)
    
    if not stored:
        return False, "OTP not found or expired"
    
    # Check expiry
    if datetime.utcnow() > stored['expires_at']:
        del otp_storage[phone_or_email]
        return False, "OTP expired"
    
    # Check attempts
    if stored['attempts'] >= 3:
        del otp_storage[phone_or_email]
        return False, "Too many incorrect attempts"
    
    # Verify OTP
    if stored['otp'] == otp:
        del otp_storage[phone_or_email]
        return True, "OTP verified"
    else:
        otp_storage[phone_or_email]['attempts'] += 1
        return False, f"Incorrect OTP. {3 - stored['attempts']} attempts remaining"

def send_otp_sms(phone, otp):
    """
    SMS OTP sending disabled - using Gmail OTP only
    
    This function is kept for backward compatibility but redirects to email.
    For production, all OTP will be sent via email.
    """
    
    print(f"\n{'='*60}")
    print(f"📱 SMS OTP DISABLED - Using Email OTP Instead")
    print(f"{'='*60}")
    print(f"Phone: {phone}")
    print(f"OTP: {otp} (shown for development only)")
    print(f"⚠️  Please use email OTP for production")
    print(f"{'='*60}\n")
    
    return True

def send_otp_email(email, otp):
    """
    Send OTP via Gmail SMTP
    
    Gmail: yvsns7035@gmail.com
    App Password: ilmr xcgh uvcc bfdc
    """
    
    # ALWAYS print to console (backup/development)
    print(f"\n{'='*60}")
    print(f"📧 EMAIL OTP to {email}")
    print(f"{'='*60}")
    print(f"Your Food Buddy's OTP is: {otp}")
    print(f"Valid for 5 minutes")
    print(f"{'='*60}\n")
    
    # Send via Gmail SMTP
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        # Gmail Configuration
        GMAIL_SENDER = "yvsns7035@gmail.com"
        GMAIL_APP_PASSWORD = "ilmrxcghuvccbfdc"  # Remove spaces from app password
        
        # Create email message
        message = MIMEMultipart("alternative")
        message["From"] = f"Food Buddy's <{GMAIL_SENDER}>"
        message["To"] = email
        message["Subject"] = "Your OTP Code - Food Buddy's"
        
        # HTML email body
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Arial', sans-serif; background-color: #0D0D0D; color: #ffffff; margin: 0; padding: 0; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 40px 20px; }}
                .header {{ text-align: center; margin-bottom: 40px; }}
                .logo {{ font-family: 'Pacifico', cursive; font-size: 36px; color: #FF5722; margin-bottom: 10px; }}
                .content {{ background: rgba(36,36,36,0.88); border: 1px solid rgba(255,255,255,0.08); border-radius: 20px; padding: 40px; text-align: center; }}
                .otp-box {{ background: rgba(255,87,34,0.1); border: 2px solid #FF5722; border-radius: 12px; padding: 20px; margin: 30px 0; }}
                .otp-code {{ font-size: 48px; font-weight: bold; color: #FF5722; letter-spacing: 8px; margin: 10px 0; }}
                .info {{ color: #999999; font-size: 14px; margin: 20px 0; }}
                .footer {{ text-align: center; margin-top: 40px; color: #666666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">🍕 Food Buddy's</div>
                </div>
                <div class="content">
                    <h2 style="color: #ffffff; margin-top: 0;">Your OTP Code</h2>
                    <p style="color: #cccccc;">Use this code to complete your verification:</p>
                    <div class="otp-box">
                        <div class="otp-code">{otp}</div>
                    </div>
                    <div class="info">
                        <p>⏰ This code will expire in <strong>5 minutes</strong></p>
                        <p>🔒 Do not share this code with anyone</p>
                    </div>
                    <p style="color: #999999; font-size: 14px; margin-top: 30px;">
                        If you didn't request this code, please ignore this email.
                    </p>
                </div>
                <div class="footer">
                    <p>© 2026 Food Buddy's. All rights reserved.</p>
                    <p>Delivering delicious food to your doorstep! 🍔🍕🍟</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Attach HTML body
        message.attach(MIMEText(html_body, "html"))
        
        # Send email via Gmail SMTP
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_SENDER, GMAIL_APP_PASSWORD)
            server.send_message(message)
        
        print(f"✅ Email sent successfully via Gmail SMTP to {email}!")
        return True
        
    except Exception as e:
        print(f"⚠️ Failed to send email via Gmail: {e}")
        print(f"💡 OTP printed to console above (fallback)")
        return True  # Return True so process continues with console OTP
    
    return True