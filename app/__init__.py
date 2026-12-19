"""Recipe Box API — secured (the state of the project at the end of BE104).

One Flask + SQLite file that does everything: users with hashed passwords,
registration and login, JSON Web Tokens, ownership and admin checks, and a
before_request hook plus decorators so every protected route is guarded in
one place.

It works. It is also one file, with its settings hard-coded, every query
written by hand, and every request handled one at a time. BE105 starts here.
"""

from app.config import DevelopmentConfig, TestingConfig, ProductionConfig
from app.extensions import cache, db, limiter, migrate

from flask import Flask, g, request, jsonify  # only for before_request/teardown
from flask_migrate import Migrate
import jwt  # for load_current_user, unless you move that too


def create_app(config_name="development"):
    app = Flask(__name__)

    if config_name == "development":
        app.config.from_object(DevelopmentConfig)
    elif config_name == "testing":
        app.config.from_object(TestingConfig)
    elif config_name == "production":
        app.config.from_object(ProductionConfig)
    else:
        raise ValueError(f"Unknown config name: {config_name}")


    db_path = app.config.get("DATABASE")
    print("DB PATH (from config):", db_path)

    @app.get("/debug-config")
    def debug_config():
        return {"slow_url": app.config.get("SLOW_SERVICE_BASE_URL")}
    
    if not db_path:
        raise RuntimeError("DATABASE_PATH is not set...")
    
    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    
    import artworks_service.models
    import users_service.models 
    from users_service.routes import auth_bp
    from app.routes.home import home_bp
    from artworks_service.artworks_routes import artworks_bp

    print("REGISTERING BLUEPRINTS:", auth_bp, home_bp)

    app.register_blueprint(auth_bp)
    app.register_blueprint(home_bp)
    app.register_blueprint(artworks_bp, url_prefix="/artworks")

    from werkzeug.exceptions import HTTPException

    def error_response(code, message, status):
        return jsonify({"error": {"code": code, "message": message}}), status

    CODES = {
        400: "validation_error",
        401: "unauthorized",
        403: "forbidden",
        404: "not_found",
        405: "method_not_allowed",
        429: "rate_limited",
    }

    @app.errorhandler(HTTPException)
    def handle_http_error(e):
        return error_response(CODES.get(e.code, "http_error"), e.description, e.code)

    @app.errorhandler(500)
    def handle_server_error(e):
        db.session.rollback()
        return error_response("internal_error", "Something went wrong on our side.", 500)

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.before_request
    def load_current_user():
        """Runs before EVERY request. Reads the Authorization header once, verifies
        the token, and stores the identity on g so routes never repeat this code.
        A missing header is fine (anonymous request); a present-but-bad token is not.
        """
        g.current_user = None
        header = request.headers.get("Authorization", "")
        if not header:
            return None
        if not header.startswith("Bearer "):
            return jsonify({"error": "authorization header must be 'Bearer <token>'"}), 401
        token = header[len("Bearer "):]
        try:
            secret = app.config["JWT_SECRET"]
            alg = app.config["JWT_ALGORITHM"]
            claims = jwt.decode(token, secret, algorithms=[alg])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": {"code": "token_expired", "message": "Token has expired; please log in again."}}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": {"code": "invalid_token", "message": "Invalid authentication token."}}), 401
        g.current_user = {
            "id": int(claims["sub"]),
            "username": claims["username"],
            "role": claims["role"],
        }
        return None

    return app


if __name__ == "__main__":
    app.run(debug=True)
