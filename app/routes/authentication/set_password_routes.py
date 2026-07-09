from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from app.routes.authentication import auth_bp
from app.models.user_models import User
from app import db


# -------------------- SET PASSWORD --------------------
@auth_bp.route('/set-password', methods=['GET', 'POST'])
def set_password():
    # Check if reset_email is in session
    if 'reset_email' not in session:
        flash('Invalid password reset session.', 'error')
        return redirect(url_for('auth_bp.login'))

    if request.method == 'POST':
        new_password = request.form.get('new_password')
        confirm_new_password = request.form.get('confirm_new_password')

        if not new_password or not confirm_new_password:
            flash('Please fill all fields.', 'error')
            return redirect(url_for('auth_bp.set_password'))

        if new_password != confirm_new_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('auth_bp.set_password'))

        if len(new_password) < 8:
            flash('Password must be at least 8 characters long.', 'error')
            return redirect(url_for('auth_bp.set_password'))

        # Get user by email from session
        email = session['reset_email']
        user = User.query.filter_by(email=email).first()

        if not user:
            flash('User not found.', 'error')
            return redirect(url_for('auth_bp.login'))

        # Hash new password
        hashed_password = generate_password_hash(new_password)
        user.password = hashed_password
        db.session.commit()

        # Clear session
        session.pop('reset_email', None)

        flash('Password updated successfully! Please log in with your new password.', 'success')
        return redirect(url_for('auth_bp.login'))

    return render_template('set_password.html')
