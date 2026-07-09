from flask import render_template, request, redirect, url_for, flash, session
from app.routes.authentication import auth_bp
from app.models.user_models import User
from datetime import datetime, timezone
from app import db


# -------------------- VERIFY OTP --------------------
@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'pending_email' not in session:
        flash('Please sign up first.', 'error')
        return redirect(url_for('auth_bp.signup'))

    email = session['pending_email']
    user = User.query.filter_by(email=email).first()

    if not user:
        flash('User not found.', 'error')
        return redirect(url_for('auth_bp.signup'))

    if request.method == 'POST':
        otp_input = request.form.get('otp')

        if not otp_input:
            flash('Please enter the OTP.', 'error')
            return redirect(url_for('auth_bp.verify_otp'))

        # Check if OTP is expired
        current_time = datetime.now(timezone.utc)
        if user.otp_expires_at:
            # Ensure both datetimes are timezone-aware
            if user.otp_expires_at.tzinfo is None:
                user.otp_expires_at = user.otp_expires_at.replace(tzinfo=timezone.utc)
            if current_time > user.otp_expires_at:
                flash('OTP has expired. Please sign up again.', 'error')
                # Clean up unverified user
                db.session.delete(user)
                db.session.commit()
                session.pop('pending_email', None)
                return redirect(url_for('auth_bp.signup'))

        # Check if OTP matches
        if otp_input == user.otp_code:
            # Verify the user
            user.is_verified = True
            user.otp_code = None
            user.otp_expires_at = None
            db.session.commit()

            # Clear session
            session.pop('pending_email', None)

            # Check if this was for password reset
            if 'reset_email' in session:
                flash('Account verified! Please set your new password.', 'success')
                return redirect(url_for('auth_bp.set_password'))
            else:
                flash(f'Welcome {user.username}! Your account has been verified successfully. Please log in.', 'success')
                return redirect(url_for('auth_bp.login'))
        else:
            flash('Invalid OTP. Please try again.', 'error')
            return redirect(url_for('auth_bp.verify_otp'))

    return render_template('verify_otp.html')
