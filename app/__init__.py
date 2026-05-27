from flask import Flask, jsonify, render_template
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from app import config
from app.database import db

limiter = Limiter(key_func=get_remote_address, default_limits=["200/day", "60/minute"])


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = config.SECRET_KEY
    app.config["SQLALCHEMY_DATABASE_URI"] = config.DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    limiter.init_app(app)

    from app.routes.auth import auth_bp
    from app.routes.translate import translate_bp
    from app.routes.history import history_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(translate_bp)
    app.register_blueprint(history_bp)

    limiter.limit("5/minute")(auth_bp)
    limiter.limit("20/minute")(translate_bp)
    limiter.limit("60/minute")(history_bp)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return jsonify({"status": "ok"})

    @app.errorhandler(429)
    def rate_limit_error(e):
        return jsonify({"error": "Too many requests. Please slow down."}), 429

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Route not found"}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"error": "Something went wrong on our end"}), 500

    with app.app_context():
        db.create_all()

    return app
