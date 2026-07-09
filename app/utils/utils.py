from flask import session, redirect, url_for
from functools import wraps

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('user_dashboard_bp.dashboard'))
        return f(*args, **kwargs)
    return decorated_function 


def guest_or_user_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard_bp.Dashboard'))
        return f(*args, **kwargs)
    return decorated_function
