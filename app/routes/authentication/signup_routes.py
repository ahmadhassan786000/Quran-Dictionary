from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from datetime import datetime, timezone, timedelta
from app.routes.authentication import auth_bp
from app.models.user_models import User
from flask_mail import Message
from app import db, mail
import random


# -------------------- SIGNUP --------------------
@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    # Clean up unverified users with is_verified status
    unverified_users = User.query.filter_by(is_verified=False).all()
    for user in unverified_users:
        db.session.delete(user)
        db.session.commit()

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if not username or not email or not password:
            flash('Please fill all fields.', 'error')
            return redirect(url_for('auth_bp.signup'))


        # Check if email already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered!', 'error')
            return redirect(url_for('auth_bp.signup'))

        # Password must match
        if password != confirm_password:
            flash('Password match invalid.', 'error')
            return redirect(url_for('auth_bp.signup'))

        # Generate 4-digit OTP
        otp = str(random.randint(1000, 9999))

        # Hash password
        hashed_password = generate_password_hash(password)

        # Create new user with OTP (not verified yet)
        new_user = User(
            username=username,
            email=email,
            password=hashed_password,
            role='user',
            otp_code=otp,
            otp_expires_at=datetime.now(timezone.utc) + timedelta(minutes=1),
            is_verified=False
        )
        db.session.add(new_user)
        db.session.commit()

        # Send OTP email
        try:
            msg = Message(
                'Your OTP Code - Quran Dictionary',
                sender=mail.default_sender,
                recipients=[email]
            )
            msg.body = f'Your OTP code is: {otp}\n\nThis code will expire in 1 minute.\n\nPlease enter this code to verify your account.'
            mail.send(msg)
        except Exception as e:
            print(f"Email sending failed: {e}")
            flash('Failed to send OTP. Please try again.', 'error')
            return redirect(url_for('auth_bp.signup'))

        # Store email in session for OTP verification
        session['pending_email'] = email

        flash('OTP sent to your email. Please verify your account.', 'success')
        return redirect(url_for('auth_bp.verify_otp'))

    return render_template('signup.html')
