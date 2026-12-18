from flask import Blueprint, request, jsonify
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

from users_service.auth_helpers import (
    user_to_dict,
    issue_token,
    TOKEN_TTL_MINUTES,
    login_required,
    admin_required,
)
from users_service.extensions import db, limiter
from users_service.models import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
@limiter.limit("3 per minute")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400
    if len(password) < 8:
        return jsonify({"error": "password must be at least 8 characters"}), 400

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role="user",
    )

    try:
        db.session.add(user)
        db.session.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "that username is taken"}), 409

    return jsonify({
        "id": user.id,
        "username": user.username,
        "role": user.role,
    }), 201

@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    user = User.query.filter_by(username=username).first()

    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "invalid username or password"}), 401

    return jsonify(
        {
            "token": issue_token(user),
            "token_type": "Bearer",
            "expires_in": TOKEN_TTL_MINUTES * 60,
            "user": user_to_dict(user),
        }
    )