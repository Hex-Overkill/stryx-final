# app/__init__.py
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from werkzeug.utils import secure_filename 

# Extensions
db = SQLAlchemy()
login_manager = LoginManager()

# YouTube ID filter
def extract_yt_id(url):
    if not url:
        return ""
    if "youtu.be/" in url:
        return url.split("youtu.be/")[1].split("?")[0]
    if "watch?v=" in url:
        return url.split("watch?v=")[1].split("&")[0]
    return url

def create_app():
    app = Flask(__name__)

    # Config
    app.config["SECRET_KEY"] = "stryx-secret"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///db.sqlite3"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["UPLOAD_FOLDER"] = "app/static/uploads"

    # Init extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    # Register Jinja filter
    app.jinja_env.filters["ytid"] = extract_yt_id

    # Import models here to avoid circular imports
    from .models import User

    # User loader
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from .routes.auth import auth_bp
    from .routes.admin_routes import admin_bp
    from .routes.user import user_bp
    from .routes.license import license_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(license_bp)

    # DB setup
    with app.app_context():
        db.create_all()

        # Default admin
        from werkzeug.security import generate_password_hash
        if not User.query.filter_by(email="androreaper5@gmail.com").first():
            admin = User(
                username="admin",       # username field required
                email="androreaper5@gmail.com",
                password=generate_password_hash("31210151"),
                profile_pic=None,
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()

    return app
