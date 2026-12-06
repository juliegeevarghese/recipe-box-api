import secrets 

class Config:
    JWT_ALGORITHM = "HS256"
    JWT_SECRET = secrets.token_hex(32)
    # shared settings go here
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60  # seconds
    RATELIMIT_STORAGE_URI = "memory://" 

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"

class TestingConfig(Config):
    DEBUG = False
    TESTING = True
    DATABASE = "recipes-test.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"

class ProductionConfig(Config):
    DEBUG = False
    DATABASE = "recipes.db"
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE}"