import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    DATABASE = os.environ.get("DATABASE_PATH")
    SLOW_SERVICE_BASE_URL = os.environ.get("SLOW_SERVICE_BASE_URL")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + DATABASE if DATABASE else None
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
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300  # seconds

class ProductionConfig(Config):
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 300