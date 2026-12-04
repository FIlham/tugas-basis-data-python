import hmac
import os
import secrets

from flask import Flask, abort, redirect, request, session, url_for

from config import Config
from db import init_app
from routes.buku import bp as buku_bp
from routes.peminjaman import bp as peminjaman_bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = secrets.token_hex(32)

    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    def csrf_token():
        if "_csrf_token" not in session:
            session["_csrf_token"] = secrets.token_hex(32)
        return session["_csrf_token"]

    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def check_csrf():
        if request.method != "POST":
            return None

        token = session.get("_csrf_token", "")
        submitted = request.form.get("csrf_token", "")
        if not token or not hmac.compare_digest(token, submitted):
            abort(400)

    init_app(app)
    app.register_blueprint(buku_bp)
    app.register_blueprint(peminjaman_bp)

    @app.get("/")
    def index():
        return redirect(url_for("buku.index"))

    return app


if __name__ == "__main__":
    create_app().run(
        debug=os.environ.get("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"}
    )
