import secrets 

class Config:
    JWT_ALGORITHM = "HS256"
    JWT_SECRET = secrets.token_hex(32)
    # shared settings go here

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = "recipes.db"

class TestingConfig(Config):
    DEBUG = False
    TESTING = True
    DATABASE = "recipes-test.db"

class ProductionConfig(Config):
    DEBUG = False
    DATABASE = "recipes.db"