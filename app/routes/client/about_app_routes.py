from app.utils.utils import guest_or_user_required
from app.routes.client import user_dashboard_bp
from flask import render_template, session


# -------------------- ABOUT --------------------
@user_dashboard_bp.route('/about')
@guest_or_user_required
def about():
    username = session.get('username', 'Guest')
    email = session.get('email', '')
    role = session.get('role', 'guest')

    return render_template('about.html', username=username, email=email, role=role)


