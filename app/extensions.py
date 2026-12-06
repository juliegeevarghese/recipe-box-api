from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


from flask_migrate import Migrate 

migrate = Migrate()


from flask_caching import Cache

cache = Cache()


from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)