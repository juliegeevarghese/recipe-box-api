from datetime import datetime, timedelta
import jwt
from werkzeug.security import generate_password_hash, check_password_hash
from flask import current_app
from app.models import Recipe, User
from app.extensions import db
from sqlalchemy.exc import IntegrityError 


def validate_recipe_payload(data):
    if not data or not data.get("title") or not data.get("ingredients"):
        # return an error *description*, NOT a Flask response
        return {"error": "title and ingredients are required"}
    return None


def auth_login(username: str, password: str):
    if not username or not password:
        return {"error": "username and password are required"}, 400

    user = User.query.filter_by(username=username).first()
    if user is None:
        return {"error": "invalid credentials"}, 401

    if not check_password_hash(user.password_hash, password):
        return {"error": "invalid credentials"}, 401

    payload = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(minutes=30),
    }

    # IMPORTANT: use the same module-level constants from app.__init__
    from app import JWT_SECRET, JWT_ALGORITHM  # local import to avoid circular import

    if not isinstance(JWT_SECRET, str) or not JWT_SECRET:
        return {"error": "JWT secret is not configured correctly"}, 500

    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return {"token": token}, 200 


def auth_register(username: str, email: str, password: str):
    username = (username or "").strip()
    email = (email or "").strip()
    password = password or ""

    if not username or not email or not password:
        return {"error": "Missing username, email, or password"}, 400

    password_hash = generate_password_hash(password)

    user = User(
        username=username,
        email=email,
        password_hash=password_hash
    )

    try: 
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        return {"error": "User already exists"}, 409

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
    }, 201


def get_recipes_count_service():
    count = db.session.query(Recipe).count()
    return {"count": count}, 200 


def list_recipes_service(user):
    query = Recipe.query.order_by(Recipe.id)
    if user is None:
        query = query.filter(Recipe.is_public == 1)
    elif user["role"] != "admin":
        query = query.filter(
            (Recipe.is_public == 1) | (Recipe.owner_id == user["id"])
        )

    recipes = query.all()

    return [
        {
            "id": r.id,
            "title": r.title,
            "ingredients": r.ingredients,
            "instructions": r.instructions,
            "is_public": bool(r.is_public),
        }
        for r in recipes
    ]


def get_recipe_service(recipe_id, user):
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        return {"error": "recipe not found"}, 404

    if not recipe.is_public:
        if user is None:
            return {"error": "authentication required"}, 401
        if user["id"] != recipe.owner_id:
            return {"error": "this recipe is private"}, 403

    body = {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
    }
    return body, 200 