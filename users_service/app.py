from flask import Flask

import os
from users_service.config import UsersConfig
from users_service.extensions import db, migrate
from users_service import models


import os

import jwt
from flask import Flask, g, jsonify, request

from users_service.config import UsersConfig
from users_service.extensions import db, migrate
from users_service import models


def create_app():
    app = Flask(__name__)
    app.config.from_object(UsersConfig)

    db.init_app(app)
    migrate.init_app(app, db, directory=os.path.join(os.path.dirname(__file__), "migrations"))

    from users_service.routes import auth_bp
    app.register_blueprint(auth_bp)

    @app.before_request
    def load_current_user():
        """Runs before every request. A missing header means an anonymous request;
        a present-but-bad token is rejected."""
        g.current_user = None
        header = request.headers.get("Authorization", "")
        if not header:
            return None

        def err(code, message):
            return jsonify({"error": {"code": code, "message": message}}), 401

        if not header.startswith("Bearer "):
            return err("invalid_authorization_header", "Authorization header must be 'Bearer <token>'.")

        token = header[len("Bearer "):]
        try:
            claims = jwt.decode(
                token,
                app.config["JWT_SECRET"],
                algorithms=[app.config["JWT_ALGORITHM"]],
            )
        except jwt.ExpiredSignatureError:
            return err("token_expired", "Token expired, please log in again.")
        except jwt.InvalidTokenError:
            return err("invalid_token", "Invalid token.")

        g.current_user = {
            "id": int(claims["sub"]),
            "username": claims["username"],
            "role": claims.get("role", "user"),
        }
        return None

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "users"}, 200

    return app