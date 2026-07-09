from flask import redirect, url_for, flash, session
from datetime import datetime, timezone, timedelta
from app.routes.authentication import auth_bp
from app.models.user_models import User
from flask_mail import Message
from app import db, mail
import random


# -------------------- RESEND OTP --------------------
@auth_bp.route('/resend-otp')
def resend_otp():
    if 'pending_email' not in session:
        flash('Please sign up first.', 'error')
        return redirect(url_for('auth_bp.signup'))

    email = session['pending_email']
    user = User.query.filter_by(email=email).first()

    if not user:
        flash('User not found.', 'error')
        return redirect(url_for('auth_bp.signup'))

    # Generate new 4-digit OTP
    otp = str(random.randint(1000, 9999))

    # Update user with new OTP
    user.otp_code = otp
    user.otp_expires_at = datetime.now(timezone.utc) + timedelta(minutes=1)
    db.session.commit()

    # Send OTP email
    try:
        msg = Message(
            'Your New OTP Code - Quran Dictionary',
            sender=mail.default_sender,
            recipients=[email]
        )
        msg.body = f'Your new OTP code is: {otp}\n\nThis code will expire in 1 minute.\n\nPlease enter this code to verify your account.'
        mail.send(msg)
    except Exception as e:
        print(f"Email sending failed: {e}")
        flash('Failed to resend OTP. Please try again.', 'error')
        return redirect(url_for('auth_bp.verify_otp'))

    flash('New OTP sent to your email.', 'success')
    return redirect(url_for('auth_bp.verify_otp'))
