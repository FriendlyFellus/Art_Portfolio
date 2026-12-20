from flask import Blueprint, jsonify
from users_service.routes_helpers import login_required

print("IMPORTING HOME BLUEPRINT")

home_bp = Blueprint("home", __name__)

@home_bp.get("/")
@login_required
def hello():
    return jsonify(
        {
            "message": "Recipe Box API (secured)",
            "recipes": "/recipes",
            "register": "POST /register",
            "login": "POST /login",
        }
    )