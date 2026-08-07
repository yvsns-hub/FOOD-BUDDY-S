import random
import string
from datetime import datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from db_firestore import db

otps_collection = db.collection('otps')


def generate_otp(length=6):
    """Generate a random OTP"""
    return ''.join(random.choices(string.digits, k=length))


def store_otp(phone_or_email, otp, expiry_minutes=5):
    """Store OTP in Firestore with expiry time"""
    identifier = phone_or_email.lower().strip()
    otps_collection.document(identifier).set({
        'identifier': identifier,
        'otp': str(otp),
        'expires_at': (datetime.utcnow() + timedelta(minutes=expiry_minutes)).isoformat(),
        'attempts': 0
    })


def verify_otp(phone_or_email, otp):
    """Verify OTP from Firestore"""
    identifier = phone_or_email.lower().strip()
    doc_ref = otps_collection.document(identifier)
    doc = doc_ref.get()

    if not doc.exists:
        return False, "OTP not found or expired"

    stored = doc.to_dict()

    # Check expiry
    expires_at = datetime.fromisoformat(stored['expires_at'])
    if datetime.utcnow() > expires_at:
        doc_ref.delete()
        return False, "OTP expired"

    # Check attempts
    if stored.get('attempts', 0) >= 3:
        doc_ref.delete()
        return False, "Too many incorrect attempts"

    # Verify OTP
    if str(stored.get('otp')) == str(otp):
        doc_ref.delete()
        return True, "OTP verified"
    else:
        new_attempts = stored.get('attempts', 0) + 1
        doc_ref.update({'attempts': new_attempts})
        remaining = 3 - new_attempts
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
        import socket
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart

        GMAIL_SENDER = os.getenv('GMAIL_SENDER', 'foodbuddys99@gmail.com')
        GMAIL_APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD', 'urxoaezrriiryaxl')
        clean_password = GMAIL_APP_PASSWORD.replace(" ", "").strip()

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

        # Force IPv4 socket resolution to fix Render/Linux 'Errno 101 Network is unreachable' IPv6 issue
        old_getaddrinfo = socket.getaddrinfo
        def getaddrinfo_ipv4(host, port, family=0, type=0, proto=0, flags=0):
            return old_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)

        socket.getaddrinfo = getaddrinfo_ipv4
        try:
            # Try Port 587 (TLS) first (preferred on Render/Cloud hosts), then fallback to Port 465 (SSL)
            try:
                with smtplib.SMTP("smtp.gmail.com", 587, timeout=10) as server:
                    server.starttls()
                    server.login(GMAIL_SENDER, clean_password)
                    server.send_message(message)
            except Exception as e_tls:
                print(f"⚠️ Port 587 TLS attempt failed: {e_tls}. Retrying with Port 465 SSL...")
                with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
                    server.login(GMAIL_SENDER, clean_password)
                    server.send_message(message)

            print(f"✅ Email sent successfully via Gmail SMTP to {email}!")
            return True
        finally:
            socket.getaddrinfo = old_getaddrinfo

    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False