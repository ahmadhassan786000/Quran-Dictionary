from flask import Flask, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from app.config.config import Config
from sqlalchemy import text
import random

# global db instance
db = SQLAlchemy()
mail = Mail()

def create_app():
    flask_app = Flask(__name__)
    flask_app.config.from_object(Config)

    # Add shuffle filter to Jinja2
    flask_app.jinja_env.filters['shuffle'] = lambda seq: random.sample(seq, len(seq)) if seq else []

    db.init_app(flask_app)
    mail.init_app(flask_app)

    # --- Check PostgreSQL Connection ---
    with flask_app.app_context():
        try:
            db.session.execute(text("SELECT 1"))
            print(" Database connection successful! ")
        except Exception as e:
            print(" Database connection failed: ", e)

    # --- Import and register blueprints ---
    # Import route modules to register routes before blueprint registration
    from app.routes import authentication, admin, client

    # Import all route modules to ensure decorators are executed
    import app.routes.authentication.login_routes
    import app.routes.authentication.signup_routes
    import app.routes.authentication.verify_otp_routes
    import app.routes.authentication.resend_otp_routes
    import app.routes.authentication.logout_routes
    import app.routes.authentication.forget_password_routes
    import app.routes.authentication.set_password_routes
    import app.routes.client.client_dashboard_routes
    import app.routes.client.search_word_routes
    import app.routes.client.take_quiz_routes
    import app.routes.client.about_app_routes
    import app.routes.admin.admin_dashboard_routes
    import app.routes.admin.add_word_routes
    import app.routes.admin.edit_word_routes
    import app.routes.admin.delete_word_routes

    flask_app.register_blueprint(authentication.auth_bp)
    flask_app.register_blueprint(client.user_dashboard_bp)
    flask_app.register_blueprint(admin.admin_dashboard_bp)

    # --- Root route redirect ---
    @flask_app.route('/')
    def root():
        return redirect(url_for('user_dashboard_bp.dashboard'))


    return flask_app
