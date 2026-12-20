from flask import Blueprint, request, jsonify, g
from artworks_service.auth_helpers import login_required
from artworks_service.extensions import db, limiter
from artworks_service.models import Artwork
from artworks_service.artworks_helpers import is_owner_or_admin, artwork_to_dict
from artworks_service.artworks_service import (
    list_favorites_for_user,
    list_artworks,
    get_artwork_by_id,
    favorite_artwork,
    unfavorite_artwork,
)

artworks_bp = Blueprint("artwork", __name__)


def error_response(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status

DEFAULT_PER_PAGE = 10
MAX_PER_PAGE = 50


def parse_pagination():
    """Return (page, per_page, error). error is a ready-made response or None."""
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", DEFAULT_PER_PAGE))
    except ValueError:
        return None, None, error_response(
            "validation_error", "page and per_page must be integers.", 400
        )

    if page < 1 or per_page < 1 or per_page > MAX_PER_PAGE:
        return None, None, error_response(
            "validation_error",
            f"page must be at least 1 and per_page must be between 1 and {MAX_PER_PAGE}.",
            400,
        )
    return page, per_page, None

@artworks_bp.get("")
def list_all_artworks():
    """Artworks are public: anyone can browse the portfolio."""
    page, per_page, err = parse_pagination()
    if err:
        return err

    result = list_artworks(page, per_page)
    return jsonify({
        "items": [artwork_to_dict(a) for a in result.items],
        "page": result.page,
        "per_page": result.per_page,
        "total": result.total,
        "pages": result.pages,
    })


@artworks_bp.get("/<int:artwork_id>")
def get_artwork(artwork_id):
    artwork = get_artwork_by_id(artwork_id)
    if artwork is None:
        return error_response("not_found", "Artwork not found.", 404)
    return jsonify(artwork_to_dict(artwork))


@artworks_bp.post("")
@login_required
def create_artwork():
    data = request.get_json(silent=True)
    required = ("title", "description", "image_path")
    if not data or not all(data.get(field) for field in required):
        return error_response(
            "validation_error",
            "title, description and image_path are required.",
            400,
        )

    artwork = Artwork(
        title=data["title"],
        description=data["description"],
        image_path=data["image_path"],
        user_id=g.current_user["id"],
    )
    db.session.add(artwork)
    db.session.commit()

    return jsonify(artwork_to_dict(artwork)), 201


@artworks_bp.patch("/<int:artwork_id>")
@login_required
def update_artwork(artwork_id):
    artwork = get_artwork_by_id(artwork_id)
    if artwork is None:
        return error_response("not_found", "Artwork not found.", 404)

    if not is_owner_or_admin(artwork):
        return error_response("forbidden", "You can only edit your own artworks.", 403)

    data = request.get_json(silent=True)
    if not data:
        return error_response("validation_error", "A JSON body is required.", 400)

    updated = False
    for column in ("title", "description", "image_path"):
        if column in data:
            setattr(artwork, column, data[column])
            updated = True

    if not updated:
        return error_response("validation_error", "Nothing to update.", 400)

    db.session.commit()
    return jsonify(artwork_to_dict(artwork))


@artworks_bp.get("/mine")
@login_required
def list_my_artworks():
    user_id = g.current_user["id"]
    artworks = Artwork.query.filter_by(user_id=user_id).order_by(Artwork.id).all()
    return jsonify([artwork_to_dict(a) for a in artworks])


@artworks_bp.delete("/<int:artwork_id>")
@login_required
def delete_artwork(artwork_id):
    artwork = get_artwork_by_id(artwork_id)
    if artwork is None:
        return error_response("not_found", "Artwork not found.", 404)
    if not is_owner_or_admin(artwork):
        return error_response("forbidden", "You can only delete your own artworks.", 403)
    db.session.delete(artwork)
    db.session.commit()
    return "", 204


@artworks_bp.route("/<int:artwork_id>/favorite", methods=["POST"])
@login_required
@limiter.limit("10 per minute")
def favorite_artwork_route(artwork_id):
    user_id = g.current_user["id"]
    favorite = favorite_artwork(user_id, artwork_id)
    if favorite is None:
        return error_response("not_found", "Artwork not found.", 404)
    return jsonify({"status": "favorited", "artwork_id": artwork_id}), 201


@artworks_bp.route("/<int:artwork_id>/favorite", methods=["DELETE"])
@login_required
@limiter.limit("10 per minute")
def unfavorite_artwork_route(artwork_id):
    user_id = g.current_user["id"]
    favorite = unfavorite_artwork(user_id, artwork_id)
    if favorite is None:
        return error_response("not_found", "Artwork not found.", 404)
    return "", 204


@artworks_bp.get("/mine/favorites")
@login_required
def list_my_favorites():
    user_id = g.current_user["id"]
    artworks = list_favorites_for_user(user_id)
    return jsonify([artwork_to_dict(a) for a in artworks])