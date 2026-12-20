import os
import sys

# Add project root to sys.path so "app" can be imported
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from app.extensions import db
from app.models import User, Recipe

app = create_app()

with app.app_context():
    print("DB URI:", app.config["SQLALCHEMY_DATABASE_URI"])
    print("DB file:", app.config["DATABASE"])
    db.create_all()
    print("Tables after create_all:", db.metadata.tables.keys())