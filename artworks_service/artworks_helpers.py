from flask import g

def recipe_to_dict(recipe):
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
        "user_id": recipe.user_id,
    }

def is_owner_or_admin(recipe):
    user = g.current_user
    if user is None:
        return False
    if user["role"] == "admin":
        return True
    return recipe.user_id == user["id"]
