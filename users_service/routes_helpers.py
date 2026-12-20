import os
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import g, jsonify, current_app
import jwt
from dotenv import load_dotenv

load_dotenv()


def user_to_dict(user):
    # Never include password_hash in a response.
    return {
        "id": user.id,
        "username": user.username,
    }


def issue_token(user):
    secret = current_app.config["JWT_SECRET"]
    ttl = current_app.config["TOKEN_TTL_MINUTES"]
    alg = current_app.config["JWT_ALGORITHM"]

    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user.id),
        "username": user.username,
        "role": getattr(user, "role", "user"),
        "iat": now,
        "exp": now + timedelta(minutes=ttl),
    }
    return jwt.encode(claims, secret, algorithm=alg)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.current_user is None:
            return jsonify({
                "error": {
                    "code": "authentication_required",
                    "message": "Authentication required.",
                }
            }), 401
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if g.current_user["role"] != "admin":
            return jsonify({
                "error": {
                    "code": "forbidden",
                    "message": "Admin role required.",
                }
            }), 403
        return view(*args, **kwargs)
    return wrapper