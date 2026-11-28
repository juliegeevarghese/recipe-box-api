"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

from dataclasses import fields
from functools import wraps
from datetime import datetime, timedelta

import os
import sqlite3
import token

import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, g, jsonify, request
from app.routes.auth import auth_bp
from app.routes.recipes import recipes_bp
from app.db import init_db 

from config import DevelopmentConfig, TestingConfig, ProductionConfig
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.environ.get("JWT_SECRET")
if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET is not set")

JWT_ALGORITHM = "HS256"

DATABASE = os.environ.get("DATABASE_URL")
if not DATABASE:
    raise RuntimeError("DATABASE_URL is not set")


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

    # register the auth blueprint
    app.register_blueprint(auth_bp) 
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    init_db(app)  # initialize the database (create tables if they don't exist)

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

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

    @app.post("/recipes")
    def create_recipe():
        # 1 Read Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        # 2 Pull out the token string
        token_value = auth_header.split(" ", 1)[1]

        #3 Verify token
        try:
            payload = jwt.decode(token_value, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        # 4 Store verified identity on request (for later use)
        request.user = {
            "id": payload.get("sub"),
            "username": payload.get("username"),
            "role": payload.get("role"),
        }

        # 5 Existing create logic
        data = request.get_json(silent=True)
        if not data or not data.get("title") or not data.get("ingredients"):
            return jsonify({"error": "title and ingredients are required"}), 400

        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
                "VALUES (?, ?, ?, ?, ?)",
                (
                    data["title"],
                    data["ingredients"],
                    data.get("instructions", ""),
                    1 if data.get("is_public", True) else 0,
                    request.user["id"],
                ),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409

        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return jsonify(recipe_to_dict(row)), 201

    @app.patch("/recipes/<int:recipe_id>")
    @token_required
    def update_recipe(recipe_id):
        db = get_db()

        # 1) Load recipe first
        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404

        # 2) Enforce admin-or-owner
        is_owner = str(row["owner_id"]) == request.user["id"]
        is_admin = request.user.get("role") == "admin"

        if not is_owner and not is_admin:
            return jsonify({"error": "forbidden: not your recipe"}), 403

        # 3) Build update fields
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "a JSON body is required"}), 400

        fields_list, values = [], []
        for column in ("title", "ingredients", "instructions"):
            if column in data:
                fields_list.append(f"{column} = ?")
                values.append(data[column])
        if "is_public" in data:
            fields_list.append("is_public = ?")
            values.append(1 if data["is_public"] else 0)
        if not fields_list:
            return jsonify({"error": "nothing to update"}), 400

        values.append(recipe_id)
        try:
            cur = db.execute(
                f"UPDATE recipes SET {', '.join(fields_list)} WHERE id = ?", values
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify(
                {"error": "a recipe with that title already exists"}
            ), 409

        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        return jsonify(recipe_to_dict(row))

    @app.delete("/recipes/<int:recipe_id>")
    @token_required
    def delete_recipe(recipe_id):
        db = get_db()

        # 1) Load recipe first
        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404

        # 2) Enforce admin-or-owner
        is_owner = str(row["owner_id"]) == request.user["id"]
        is_admin = request.user.get("role") == "admin"

        if not is_owner and not is_admin:
            return jsonify({"error": "forbidden: not your recipe"}), 403

        # 3) Perform delete
        db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
        db.commit()
        return "", 204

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