import os
from dotenv import load_dotenv

load_dotenv()


class UsersConfig:
    SQLALCHEMY_DATABASE_URI = "sqlite:///users-dev.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = int(os.environ.get("TOKEN_TTL_MINUTES", 60))

    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET must be set")