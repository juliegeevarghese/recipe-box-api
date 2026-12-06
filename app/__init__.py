"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

from dataclasses import fields
from functools import wraps
from datetime import datetime, timedelta

import os
import token
import jwt

from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, app, g, jsonify, request
from app.routes.auth import auth_bp
from app.routes.recipes import recipes_bp
from app.extensions import db, migrate
from app.models import User, Recipe 

from config import DevelopmentConfig, TestingConfig, ProductionConfig
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.environ.get("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET is not set")

JWT_ALGORITHM = "HS256"


def create_app(config_name=None):
    app = Flask(__name__)
    # configure app based on the config_name argument
    if config_name == "development" or config_name is None:
        app.config.from_object(DevelopmentConfig)
    elif config_name == "testing":
        app.config.from_object(TestingConfig)
    elif config_name == "production":
        app.config.from_object(ProductionConfig)
    else:
        raise ValueError(f"Unknown config_name: {config_name}")

    from app.extensions import cache

    cache.init_app(app)


    from .extensions import limiter

    limiter.init_app(app)

    # initialize the database extension
    db.init_app(app)
    migrate.init_app(app, db)

    # register the auth blueprint
    app.register_blueprint(auth_bp) 
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.get("/debug-decode")
    def debug_decode():
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return {"error": "no bearer"}, 400

        token_value = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(token_value, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            return {"status": "ok", "payload": payload}, 200
        except Exception as e:
            return {
                "status": "error",
                "type": type(e).__name__,
                "message": str(e),
            }, 401

    @app.before_request
    def load_current_user():
        # Default: no user
        request.user = None

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return  # no token, leave user as None

        token_value = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(token_value, JWT_SECRET, algorithms=[JWT_ALGORITHM])
            request.user = {
                "id": int(payload["sub"]),
                "username": payload.get("username"),
                "role": payload.get("role", "user"),
            }
        except Exception:
            request.user = None
            return

    return app


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


def hash_password(plain_password: str) -> str:
    return generate_password_hash(plain_password)


def verify_password(stored_hash: str, candidate_password: str) -> bool:
    return check_password_hash(stored_hash, candidate_password)


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return (
                jsonify({"error": "Missing or invalid Authorization header"}),
                401,
            )

        token_value = auth_header.split(" ", 1)[1]

        try:
            payload = jwt.decode(token_value, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        request.user = {
            "id": payload.get("sub"),
            "username": payload.get("username"),
            "role": payload.get("role"),
        }

        return f(*args, **kwargs)

    return decorated

__all__ = ["create_app", "token_required", "JWT_SECRET", "JWT_ALGORITHM"] 