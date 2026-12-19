from artworks_service.extensions import db
from artworks_service.models import Artwork, Favorite


def list_artworks(page: int, per_page: int):
    """Newest first. The database returns only the requested page."""
    return (
        Artwork.query
        .order_by(Artwork.posted_on.desc(), Artwork.id.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

def get_artwork_by_id(artwork_id: int):
    return Artwork.query.filter(Artwork.id == artwork_id).first()


def favorite_artwork(user_id: int, artwork_id: int):
    artwork = get_artwork_by_id(artwork_id)
    if artwork is None:
        return None

    favorite = Favorite.query.filter_by(user_id=user_id, artwork_id=artwork_id).first()
    if favorite is not None:
        return favorite

    favorite = Favorite(user_id=user_id, artwork_id=artwork_id)
    db.session.add(favorite)
    db.session.commit()
    return favorite


def unfavorite_artwork(user_id: int, artwork_id: int):
    artwork = get_artwork_by_id(artwork_id)
    if artwork is None:
        return None

    favorite = Favorite.query.filter_by(user_id=user_id, artwork_id=artwork_id).first()
    if favorite is not None:
        db.session.delete(favorite)
        db.session.commit()

    return True


def list_favorites_for_user(user_id: int):
    return (
        Artwork.query
        .join(Favorite, Favorite.artwork_id == Artwork.id)
        .filter(Favorite.user_id == user_id)
        .order_by(Artwork.id)
        .all()
    )