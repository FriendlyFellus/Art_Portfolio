import os
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import g, jsonify, request
import jwt
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.environ.get("JWT_SECRET")
JWT_ALGORITHM = "HS256"
TOKEN_TTL_MINUTES = 60

if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET is not set. Copy .env.example to .env and put a long random "
        "secret in it (the .env file is gitignored and must never be committed)."
    )


def user_to_dict(user):
    # Never include password_hash in a response.
    return {
        "id": user.id,
        "username": user.username,
        "role": user.role,
    }

def issue_token(user):
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_TTL_MINUTES),
    }
    return jwt.encode(claims, JWT_SECRET, algorithm=JWT_ALGORITHM)

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header:
            return jsonify({"error": "authentication required"}), 401
        if g.current_user is None:
            return jsonify({"error": "invalid or expired token"}), 403
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if g.current_user["role"] != "admin":
            return jsonify({"error": "admin role required"}), 403
        return view(*args, **kwargs)

    return wrapper