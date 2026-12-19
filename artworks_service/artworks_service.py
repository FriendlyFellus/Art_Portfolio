from artworks_service.extensions import db
from artworks_service.models import Recipe, Favorite

def list_recipes_for_user(user):
    query = Recipe.query

    if user is None:
        query = query.filter(Recipe.is_public == 1)
    elif user["role"] != "admin":
        query = query.filter(
        (Recipe.is_public == 1) | (Recipe.user_id == user["id"])
        )

    query = query.order_by(Recipe.id)

    return query.all()

def get_recipe_by_id(recipe_id: int):
    return Recipe.query.filter(Recipe.id == recipe_id).first()

def favorite_recipe(user_id: int, recipe_id: int):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return None

    favorite = Favorite.query.filter_by(user_id=user_id, recipe_id=recipe_id).first()
    if favorite is not None:
        return favorite

    favorite = Favorite(user_id=user_id, recipe_id=recipe_id)
    db.session.add(favorite)
    db.session.commit()
    return favorite   

def unfavorite_recipe(user_id: int, recipe_id: int):
    recipe = get_recipe_by_id(recipe_id)
    if recipe is None:
        return None

    favorite = Favorite.query.filter_by(user_id=user_id, recipe_id=recipe_id).first()
    if favorite is not None:
        db.session.delete(favorite)
        db.session.commit()
        return True

    return True

def list_favorites_for_user(user_id: int):
    favorites = Favorite.query.filter_by(user_id=user_id).all()
    recipes = [fav.recipe for fav in favorites]
    return recipes
