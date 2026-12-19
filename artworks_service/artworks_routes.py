
from flask import Blueprint, request, jsonify,g
import sqlite3
from artworks_service.auth_helpers import login_required, internal_service_required
from artworks_service.extensions import db, limiter
from artworks_service.models import Recipe, Favorite
from artworks_service.recipe_helpers import is_owner_or_admin, recipe_to_dict
from artworks_service.recipe_service import (
    list_favorites_for_user, 
    list_recipes_for_user, 
    get_recipe_by_id,
    favorite_recipe,
    unfavorite_recipe
)
recipes_bp = Blueprint("recipe", __name__)

@recipes_bp.get("")
#@cache.cached()
def list_recipes():
    """Public recipes for everyone; a logged-in user also sees their own private
    ones; an admin sees everything."""
    user = g.current_user
    recipes = list_recipes_for_user(user)
    return jsonify([recipe_to_dict(r) for r in recipes])

@recipes_bp.get("/<int:recipe_id>")
#@cache.cached()
def get_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if not recipe.is_public:
        if g.current_user is None:
            return jsonify({"error": "authentication required"}), 401
        # is_owner_or_admin currently expects a row; we need it to work with models
        if not is_owner_or_admin(recipe):
            return jsonify({"error": "this recipe is private"}), 403

    return jsonify(recipe_to_dict(recipe))

@recipes_bp.post("")
@login_required
def create_recipe():
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400

    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions",""),
        is_public=data.get("is_public", True),
        user_id=g.current_user["id"]
    )

    try:
        db.session.add(recipe)
        db.session.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe_to_dict(recipe)), 201

@recipes_bp.patch("/<int:recipe_id>")
@login_required
def update_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if not is_owner_or_admin(recipe):
        return jsonify({"error": "you can only edit your own recipes"}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    updated = False

    for column in ("title", "ingredients", "instructions"):
        if column in data:
            setattr(recipe, column, data[column])
            updated = True

    if "is_public" in data:
        recipe.is_public = data["is_public"]
        updated = True

    if not updated:
        return jsonify({"error": "nothing to update"}), 400

    try:
        db.session.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe_to_dict(recipe))


@recipes_bp.get("/mine")
@login_required
@internal_service_required
def list_my_recipes():
    user_id = g.current_user["id"]
    recipes = Recipe.query.filter_by(user_id=user_id).order_by(Recipe.id).all()
    return jsonify([recipe_to_dict(r) for r in recipes])

@recipes_bp.delete("/<int:recipe_id>")
@login_required
def delete_recipe(recipe_id):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    if not is_owner_or_admin(recipe):
        return jsonify({"error": "you can only delete your own recipes"}), 403
    db.session.delete(recipe)
    db.session.commit()
    return "", 204

@recipes_bp.route("/<int:recipe_id>/favorite", methods=["POST"])
@login_required
@limiter.limit("10 per minute")
def favorite_recipe_route(recipe_id):
    user_id = g.current_user["id"]
    favorite = favorite_recipe(user_id, recipe_id)

    if favorite is None:
        return jsonify({"error": "recipe not found"}), 404
    else:
        return jsonify({"status": "favorited", "recipe_id": recipe_id}), 201

@recipes_bp.route("/<int:recipe_id>/favorite", methods=["DELETE"])
@login_required
@limiter.limit("10 per minute")
def unfavorite_recipe_route(recipe_id):
    user_id = g.current_user["id"]
    favorite = unfavorite_recipe(user_id, recipe_id)
    if favorite is None:
        return jsonify({"error": "recipe not found"}), 404
    else:
        return jsonify({"status": "unfavorited", "recipe_id": recipe_id}), 204

@recipes_bp.get("/mine/favorites")
@login_required
def list_my_favorites():
    user_id = g.current_user["id"]
    recipes = list_favorites_for_user(user_id)
    return jsonify([recipe_to_dict(r) for r in recipes])