import random
import string
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

# Use MongoDB for OTP storage (works across multiple workers)
from pymongo import MongoClient

client = MongoClient(Config.MONGODB_URI)
db = client[Config.MONGODB_DB]
otp_collection = db['otps']


def generate_otp(length=6):
    """Generate a random OTP"""
    return ''.join(random.choices(string.digits, k=length))


def store_otp(phone_or_email, otp, expiry_minutes=5):
    """Store OTP in MongoDB with expiry time"""
    otp_collection.update_one(
        {'identifier': phone_or_email},
        {'$set': {
            'identifier': phone_or_email,
            'otp': otp,
            'expires_at': datetime.utcnow() + timedelta(minutes=expiry_minutes),
            'attempts': 0
        }},
        upsert=True
    )


def verify_otp(phone_or_email, otp):
    """Verify OTP from MongoDB"""
    stored = otp_collection.find_one({'identifier': phone_or_email})

    if not stored:
        return False, "OTP not found or expired"

    # Check expiry
    if datetime.utcnow() > stored['expires_at']:
        otp_collection.delete_one({'identifier': phone_or_email})
        return False, "OTP expired"

    # Check attempts
    if stored['attempts'] >= 3:
        otp_collection.delete_one({'identifier': phone_or_email})
        return False, "Too many incorrect attempts"

    # Verify OTP
    if stored['otp'] == otp:
        otp_collection.delete_one({'identifier': phone_or_email})
        return True, "OTP verified"
    else:
        otp_collection.update_one(
            {'identifier': phone_or_email},
            {'$inc': {'attempts': 1}}
        )
        remaining = 3 - (stored['attempts'] + 1)
        return False, f"Incorrect OTP. {remaining} attempts remaining"


def send_otp_sms(phone, otp):
    """SMS disabled - using email only"""
    print(f"📱 SMS OTP DISABLED - Phone: {phone}, OTP: {otp}")
    return True


def send_otp_email(email, otp):
    """Send OTP via Gmail SMTP"""

    print(f"\n{'='*60}")
    print(f"📧 EMAIL OTP to {email}")
    print(f"{'='*60}")
    print(f"Your Food Buddy's OTP is: {otp}")
    print(f"Valid for 5 minutes")
    print(f"{'='*60}\n")

    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart

        # Read from environment variables
        GMAIL_SENDER = os.getenv('GMAIL_SENDER', 'yvsns7035@gmail.com')
        GMAIL_APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD', 'ilmrxcghuvccbfdc')

        message = MIMEMultipart("alternative")
        message["From"] = f"Food Buddy's <{GMAIL_SENDER}>"
        message["To"] = email
        message["Subject"] = "Your OTP Code - Food Buddy's"

        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; background-color: #0D0D0D; color: #ffffff; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 40px 20px; }}
                .logo {{ font-size: 36px; color: #FF5722; text-align: center; }}
                .content {{ background: #242424; border-radius: 20px; padding: 40px; text-align: center; }}
                .otp-code {{ font-size: 48px; font-weight: bold; color: #FF5722; letter-spacing: 8px; }}
                .info {{ color: #999999; font-size: 14px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="logo">🍕 Food Buddy's</div>
                <div class="content">
                    <h2 style="color:#ffffff;">Your OTP Code</h2>
                    <p style="color:#cccccc;">Use this code to complete your verification:</p>
                    <div class="otp-code">{otp}</div>
                    <div class="info">
                        <p>⏰ Expires in <strong>5 minutes</strong></p>
                        <p>🔒 Do not share this code</p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """

        message.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_SENDER, GMAIL_APP_PASSWORD)
            server.send_message(message)

        print(f"✅ Email sent successfully via Gmail SMTP to {email}!")
        return True

    except Exception as e:
        print(f"⚠️ Failed to send email: {e}")
        return True