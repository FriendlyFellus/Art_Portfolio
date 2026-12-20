import os
from dotenv import load_dotenv

load_dotenv()

import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()

class Config:
    POSTGRES_USER = os.environ.get("POSTGRES_USER")
    POSTGRES_PASSWORD = os.environ.get("POSTGRES_PASSWORD")
    POSTGRES_DB = os.environ.get("POSTGRES_DB")
    POSTGRES_HOST = os.environ.get("POSTGRES_HOST")
    POSTGRES_PORT = os.environ.get("POSTGRES_PORT", "5432")

    DATABASE = os.environ.get("DATABASE_PATH")

    if POSTGRES_USER and POSTGRES_PASSWORD and POSTGRES_DB and POSTGRES_HOST:
        SQLALCHEMY_DATABASE_URI = (
            f"postgresql+psycopg://{quote_plus(POSTGRES_USER)}:"
            f"{quote_plus(POSTGRES_PASSWORD)}@{POSTGRES_HOST}:"
            f"{POSTGRES_PORT}/{POSTGRES_DB}"
        )
    elif DATABASE:
        SQLALCHEMY_DATABASE_URI = "sqlite:///" + DATABASE
    else:
        SQLALCHEMY_DATABASE_URI = None

    SLOW_SERVICE_BASE_URL = os.environ.get("SLOW_SERVICE_BASE_URL")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = int(os.environ.get("TOKEN_TTL_MINUTES", 60))
    JWT_SECRET = os.environ.get("JWT_SECRET")
    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET must be set")

class DevelopmentConfig(Config):
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300  # or whatever you prefer

class TestingConfig(Config):
    DATABASE = os.environ.get("TEST_DATABASE_PATH", "instance/test.db")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + DATABASE
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300

class ProductionConfig(Config):
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300