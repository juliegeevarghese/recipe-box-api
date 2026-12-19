import secrets, os 

class Config:
    JWT_ALGORITHM = "HS256"
    JWT_SECRET = secrets.token_hex(32)
    # shared settings go here
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60  # seconds
    RATELIMIT_STORAGE_URI = "memory://" 
    SLOW_SERVICE_URL = "http://localhost:5001"

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256" 

class TestingConfig(Config):
    DEBUG = False
    TESTING = True
    DATABASE = "recipes-test.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"

class ProductionConfig(Config):
    DEBUG = False
    DATABASE = "recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"