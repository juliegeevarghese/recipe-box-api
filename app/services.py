import sqlite3 
from datetime import datetime, timedelta
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from flask import current_app

from app.db import get_db, get_recipe_count 


def validate_recipe_payload(data):
    if not data or not data.get("title") or not data.get("ingredients"):
        # return an error *description*, NOT a Flask response
        return {"error": "title and ingredients are required"}
    return None


def auth_login(username: str, password: str):
    if not username or not password:
        return {"error": "username and password are required"}, 400

    db = get_db()
    cursor = db.execute(
        "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    user = cursor.fetchone()

    if user is None:
        return {"error": "invalid credentials"}, 401

    if not check_password_hash(user["password_hash"], password):
        return {"error": "invalid credentials"}, 401

    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "role": user["role"],
        "exp": datetime.utcnow() + timedelta(minutes=30),
    }

    config = current_app.config
    JWT_SECRET = config["JWT_SECRET"]
    JWT_ALGORITHM = config.get("JWT_ALGORITHM", "HS256")

    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"token": token}, 200


def auth_register(username: str, email: str, password: str):
    username = (username or "").strip()
    email = (email or "").strip()
    password = password or ""

    if not username or not email or not password:
        return {"error": "Missing username, email, or password"}, 400

    password_hash = generate_password_hash(password)

    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return {"error": "User already exists"}, 409

    return {
        "id": cursor.lastrowid,
        "username": username,
        "email": email,
    }, 201


def get_recipes_count_service():
    count = get_recipe_count()
    return {"count": count}, 200 