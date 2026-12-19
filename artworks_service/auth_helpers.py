# Auth model for recipes service (5002):
# - JWT (Authorization: Bearer <token>) proves *who the user is*.
# - INTERNAL_SERVICE_TOKEN (X-Internal-Service-Token header) proves
#   *which service is calling* (trusted internal caller like the gateway).
#
# This service must reject:
# - missing/invalid JWT → 401 "authentication required"
# - valid JWT but missing/wrong internal token → 403
#
# Sensitive routes (like /recipes/mine) require BOTH:
# - a valid user JWT, and
# - the correct internal service token.

import os
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import g, jsonify, request
import jwt
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.environ.get("JWT_SECRET")
JWT_ALGORITHM = "HS256"
INTERNAL_SERVICE_TOKEN = os.environ.get("INTERNAL_SERVICE_TOKEN")

if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET is not set. Copy .env.example to .env and put a long random "
        "secret in it (the .env file is gitignored and must never be committed)."
    )

if not INTERNAL_SERVICE_TOKEN:
    raise RuntimeError(
        "INTERNAL_SERVICE_TOKEN is not set. Put a strong random value in .env"
    )

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.current_user is None:
            return jsonify({"error": "authentication required"}), 401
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

def internal_service_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("X-Internal-Service-Token")
        if header is None:
            return jsonify({"error": "internal caller token required"}), 403
        if header != INTERNAL_SERVICE_TOKEN:
            return jsonify({"error": "invalid internal caller token"}), 403
        return view(*args, **kwargs)
    return wrapper

def load_current_user():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    token = header[len("Bearer "):].strip()
    try:
        claims = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
            return None
    return {
        "id": int(claims["sub"]),
        "username": claims["username"],
        "role": claims["role"],
    }