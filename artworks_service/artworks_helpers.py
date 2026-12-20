from flask import g

def artwork_to_dict(artwork):
    return {
        "id": artwork.id,
        "title": artwork.title,
        "description": artwork.description,
        "image_path": artwork.image_path,
        "posted_on": artwork.posted_on.isoformat() if artwork.posted_on else None,
        "user_id": artwork.user_id,
    }


def is_owner_or_admin(artwork):
    user = g.current_user
    if user is None:
        return False
    if user["role"] == "admin":
        return True
    return artwork.user_id == user["id"]