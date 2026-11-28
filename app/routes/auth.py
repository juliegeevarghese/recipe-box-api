from flask import Blueprint, request, jsonify, g, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import jwt
import sqlite3

from app.db import get_db 


def get_jwt_secret_and_algorithm():
    config = current_app.config
    return config["JWT_SECRET"], config.get("JWT_ALGORITHM", "HS256") 


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json()

    if not data:
        return {"error": "Request body must be JSON"}, 400

    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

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

@auth_bp.post("/login")
def login():
    data = request.get_json() or {}

    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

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
        "sub": str(user["id"]),               # id as STRING
        "username": user["username"],
        "role": user["role"],                # 👈 NEW: role claim
        "exp": datetime.utcnow() + timedelta(minutes=30),
    }

    JWT_SECRET, JWT_ALGORITHM = get_jwt_secret_and_algorithm()
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM) 
    return {"token": token}, 200
