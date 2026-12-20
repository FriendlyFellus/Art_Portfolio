from flask import Flask, g

from artworks_service.config import RecipesConfig
from artworks_service.extensions import db, migrate
from artworks_service.auth_helpers import load_current_user
from artworks_service import models


def create_app():
    app = Flask(__name__)
    app.config.from_object(RecipesConfig)

    db.init_app(app)
    migrate.init_app(app, db)

    from artworks_service.recipe_routes import recipes_bp
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.before_request
    def load_user():
        g.current_user = load_current_user()

    @app.get("/health")
    def health():
        return {"status": "ok", "service": "recipes"}, 200

    return app

