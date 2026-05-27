import jwt
import datetime
from functools import wraps
from flask import request, jsonify
import bcrypt as _bcrypt
from app import config


def hash_password(password):
    return _bcrypt.hashpw(password.encode("utf-8"), _bcrypt.gensalt()).decode("utf-8")


def check_password(password, hashed):
    return _bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def create_token(user_id):
    payload = {
        "user_id": user_id,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=30)
    }
    return jwt.encode(payload, config.SECRET_KEY, algorithm="HS256")


def decode_token(token):
    return jwt.decode(token, config.SECRET_KEY, algorithms=["HS256"])


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Token is missing"}), 401

        token = auth_header.split(" ")[1]

        try:
            data = decode_token(token)
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        from app.models.user import User
        current_user = User.query.get(data["user_id"])
        if not current_user:
            return jsonify({"error": "User not found"}), 401

        return f(current_user, *args, **kwargs)
    return decorated
