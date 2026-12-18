from flask import Blueprint, request, jsonify
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

from users_service.routes_helpers import (
    user_to_dict,
    issue_token,
    TOKEN_TTL_MINUTES,
)
from users_service.extensions import db, limiter
from users_service.models import User

auth_bp = Blueprint("auth", __name__)


def error_response(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


@auth_bp.post("/register")
@limiter.limit("3 per minute")
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return error_response("validation_error", "Username and password are required.", 400)

    username = username.strip()

    if not username or not password:
        return error_response("validation_error", "Username and password are required.", 400)
    if not 3 <= len(username) <= 32:
        return error_response("validation_error", "Username must be 3-32 characters.", 400)
    if not 8 <= len(password) <= 128:
        return error_response("validation_error", "Password must be 8-128 characters.", 400)

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
    )

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error_response("username_taken", "That username is already registered.", 409)

    return jsonify({
        "id": user.id,
        "username": user.username,
        "created_at": user.created_at.isoformat(),
    }), 201


@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return error_response("validation_error", "Username and password are required.", 400)

    user = User.query.filter_by(username=username).first()

    if user is None or not check_password_hash(user.password_hash, password):
        return error_response("invalid_credentials", "Invalid username or password.", 401)

    return jsonify({
        "token": issue_token(user),
        "token_type": "Bearer",
        "expires_in": TOKEN_TTL_MINUTES * 60,
        "user": user_to_dict(user),
    })