from flask import Flask

import os
from users_service.config import UsersConfig
from users_service.extensions import db, migrate
from users_service import models


def create_app():
    app = Flask(__name__)
    app.config.from_object(UsersConfig)

    db.init_app(app)
    migrate.init_app(app, db, directory=os.path.join(os.path.dirname(__file__), "migrations"))
    from users_service import models
    from users_service.routes import auth_bp
    app.register_blueprint(auth_bp)

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "users"}, 200

    return app

