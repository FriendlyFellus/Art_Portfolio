from flask import Blueprint, request, jsonify, current_app, g
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

from users_service.routes_helpers import (
    user_to_dict,
    issue_token,
    login_required
)
from users_service.extensions import db, limiter
from users_service.models import User

auth_bp = Blueprint("auth", __name__)


def error_response(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status

import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def clean_email(value):
    """Return (email, error_message). Trims and lowercases."""
    if not isinstance(value, str):
        return None, "Email must be a string."
    value = value.strip().lower()
    if not value or len(value) > 254 or not EMAIL_RE.match(value):
        return None, "A valid email address is required."
    return value, None


def conflict_response(exc):
    """Tell a taken email apart from a taken username (works on Postgres and SQLite)."""
    if "email" in str(exc.orig).lower():
        return error_response("email_taken", "That email is already registered.", 409)
    return error_response("username_taken", "That username is already registered.", 409)

@auth_bp.post("/register")
@limiter.limit("3 per minute")
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")
    email = data.get("email")

    if not isinstance(username, str) or not isinstance(password, str) or email is None:
        return error_response("validation_error", "Username, email and password are required.", 400)

    username = username.strip()

    if not username or not password:
        return error_response("validation_error", "Username, email and password are required.", 400)
    if not 3 <= len(username) <= 32:
        return error_response("validation_error", "Username must be 3-32 characters.", 400)
    if not 8 <= len(password) <= 128:
        return error_response("validation_error", "Password must be 8-128 characters.", 400)

    email, email_err = clean_email(email)
    if email_err:
        return error_response("validation_error", email_err, 400)

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
    )

    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        return conflict_response(e)

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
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
        "expires_in": current_app.config["TOKEN_TTL_MINUTES"] * 60,
        "user": user_to_dict(user),
    })

@auth_bp.get("/profile")
@login_required
def get_profile():
    """Return the authenticated user's own profile.

    Identity comes ONLY from the verified JWT in g.current_user (set by the
    before_request hook). No id or username is accepted from the URL or body.
    """
    user = User.query.get(g.current_user["id"])

    if user is None:
        # Token was valid but the user row is gone (e.g. deleted account).
        return error_response(
            "user_not_found",
            "The authenticated user no longer exists.",
            404,
        )

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 200

@auth_bp.patch("/profile")
@login_required
def edit_profile():
    """Update the authenticated user's own profile.

    Identity comes ONLY from the verified JWT in g.current_user.
    Only `username` is updatable in this lesson; password changes are
    out of scope and will be handled separately.
    """
    user = User.query.get(g.current_user["id"])
    if user is None:
        return error_response(
            "user_not_found",
            "The authenticated user no longer exists.",
            404,
        )

    data = request.get_json(silent=True) or {}

    # Reject unknown fields so typos / unsupported updates fail loudly.
    allowed = {"username", "email"}
    unknown = set(data.keys()) - allowed
    if unknown:
        return error_response(
            "validation_error",
            f"Unsupported field(s): {', '.join(sorted(unknown))}.",
            400,
        )

    if not data:
        return error_response("validation_error", "Provide 'username' and/or 'email'.", 400)

    if "username" in data:
        new_username = data["username"]
        if not isinstance(new_username, str):
            return error_response("validation_error", "Username must be a string.", 400)
        new_username = new_username.strip()
        if not 3 <= len(new_username) <= 32:
            return error_response("validation_error", "Username must be 3-32 characters.", 400)
        user.username = new_username

    if "email" in data:
        new_email, email_err = clean_email(data["email"])
        if email_err:
            return error_response("validation_error", email_err, 400)
        user.email = new_email

    try:
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        return conflict_response(e)

    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at.isoformat(),
    }), 200

@auth_bp.get("/admin/users")
@login_required
def admin_users():
    """Admin-only: list all users. Requires a valid JWT (auth) and role == 'admin' (authz)."""
    if g.current_user["role"] != "admin":
        return error_response(
            "forbidden",
            "Admin role required.",
            403,
        )

    users = User.query.order_by(User.id).all()
    return jsonify([
        {
            "id": u.id,
            "username": u.username,
            "role": u.role,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]), 200