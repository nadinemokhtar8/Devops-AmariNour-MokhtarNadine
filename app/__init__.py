from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from markupsafe import Markup
import os

db = SQLAlchemy()


def nl2br(value):
    """Jinja2 filter: convert newlines to <br> tags."""
    if not value:
        return value
    return Markup(str(value).replace("\n", "<br>\n"))


def create_app(config=None):
    """Application factory."""
    app = Flask(__name__)
    app.jinja_env.filters["nl2br"] = nl2br

    # Default configuration
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///incidents.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if config:
        app.config.update(config)

    # Ensure the directory for SQLite database exists if using SQLite
    db_uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if db_uri.startswith("sqlite:////"):
        db_path = db_uri.replace("sqlite:////", "/")
        db_dir = os.path.dirname(db_path)
        if db_dir:
            try:
                os.makedirs(db_dir, exist_ok=True)
            except Exception:
                pass
    elif db_uri.startswith("sqlite:///"):
        db_path = db_uri.replace("sqlite:///", "")
        db_dir = os.path.dirname(db_path)
        if db_dir:
            try:
                os.makedirs(db_dir, exist_ok=True)
            except Exception:
                pass

    db.init_app(app)

    from .routes import main
    app.register_blueprint(main)

    with app.app_context():
        db.create_all()

    return app
