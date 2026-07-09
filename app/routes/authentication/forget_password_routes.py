from flask import render_template, request, redirect, url_for, flash, session
from datetime import datetime, timezone, timedelta
from app.routes.authentication import auth_bp
from app.models.user_models import User
from flask_mail import Message
from app import db, mail
import random


# -------------------- FORGOT PASSWORD --------------------
@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email').lower().strip()

        if not email:
            flash('Please enter your email address.', 'error')
            return redirect(url_for('auth_bp.forgot_password'))

        # Check if user exists
        user = User.query.filter_by(email=email).first()

        if not user:
            flash('No account found with that email.', 'error')
            return redirect(url_for('auth_bp.forgot_password'))
        
        else:
            otp = str(random.randint(1000, 9999))

            # Update user with OTP
            user.otp_code = otp
            user.otp_expires_at = datetime.now(timezone.utc) + timedelta(minutes=1)
            db.session.commit()

            # Send OTP email
            try:
                msg = Message(
                    'Your OTP Code for Password Reset - Quran Dictionary',
                    sender=mail.default_sender,
                    recipients=[email]
                )
                msg.body = f'Your OTP code is: {otp}\n\nThis code will expire in 1 minute.\n\nPlease enter this code to reset your password.'
                mail.send(msg)
            except Exception as e:
                print(f"Email sending failed: {e}")
                flash('Failed to send OTP. Please try again.', 'error')
                return redirect(url_for('auth_bp.forgot_password'))

            # Store email in session for OTP verification
            session['pending_email'] = email
            session['reset_email'] = email  # Also set for password reset after OTP

            flash('OTP sent to your email. Please verify your account to reset password.', 'success')
            return redirect(url_for('auth_bp.verify_otp'))

    return render_template('forgot_password.html')
