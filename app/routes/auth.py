from flask import Blueprint, request 
from app.services import auth_login, auth_register 
from app.extensions import limiter 


auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
@limiter.limit("3 per minute")  # Limit to 3 requests per minute
def register():
    data = request.get_json()

    if not data:
        return {"error": "Request body must be JSON"}, 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    body, status_code = auth_register(username, email, password)
    return body, status_code

@auth_bp.post("/login")
@limiter.limit("3 per minute")  # Limit to 3 requests per minute
def login():
    data = request.get_json() or {}

    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    body, status_code = auth_login(username, password)
    return body, status_code

@auth_bp.get("/me")
def me():
    user = getattr(request, "user", None)
    if user is None:
        return {"error": "user auth failed"}, 401

    return user, 200