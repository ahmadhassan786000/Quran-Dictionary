from app.routes.authentication import auth_bp
from flask import redirect, url_for, session


# -------------------- LOGOUT --------------------
@auth_bp.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('email', None)
    session.pop('role', None)
    session.pop('user_id', None)
    return redirect(url_for('user_dashboard_bp.dashboard'))

