from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash
from app.routes.authentication import auth_bp
from app.models.user_models import User
from app import db


# -------------------- LOGIN --------------------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Clean up unverified users with is_verified status
    unverified_users = User.query.filter_by(is_verified=False).all()
    for user in unverified_users:
        db.session.delete(user)
        db.session.commit()

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Check if user exists
        user = User.query.filter_by(email=email).first()

        if not user:
            flash('No account found with that email.', 'error')
            return redirect(url_for('auth_bp.login'))
        
        if not check_password_hash(user.password, password):
            flash('Incorrect password. Please try again.', 'error')
            return redirect(url_for('auth_bp.login'))


        session['username'] = user.username
        session['email'] = user.email
        session['role'] = user.role
        session['user_id'] = user.id

        # Redirect to next page if set, otherwise based on role
        next_page = session.pop('next', None)
        if next_page:
            return redirect(next_page)

        if user.role == 'admin':
            return redirect(url_for('admin_dashboard_bp.Dashboard'))
        else:
            return redirect(url_for('user_dashboard_bp.dashboard'))

    return render_template('login.html')

