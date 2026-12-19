import httpx, asyncio
from flask import Blueprint, jsonify, request, current_app
from app.services import (
    validate_recipe_payload, 
    get_recipes_count_service, 
    list_recipes_service, 
    get_recipe_service,
) 
from sqlalchemy.exc import IntegrityError
from app.models import Recipe, Rating
from app.extensions import db, cache 
from app.extensions import limiter 
#from app.auth import token_required
from async_lab.async_http import fetch_recipes_concurrent_with_timeout

recipes_bp = Blueprint("recipes", __name__)

def require_internal_service():
    token = request.headers.get("X-Internal-Service-Token")
    if token != current_app.config["INTERNAL_SERVICE_TOKEN"]:
        return {"error": "internal auth failed"}, 403

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        #"user_id": row["user_id"],
    }

@recipes_bp.get("/whoami")
def whoami():
    user = getattr(request, "user", None)
    if user is None:
        return jsonify({"user": None}), 200
    return jsonify({"user": user}), 200

@cache.cached(timeout=60, key_prefix="recipes_all") 
@recipes_bp.get("")
def list_recipes():
    user = getattr(request, "user", None)
    if user is None:
        return {"error": "user auth failed"}, 401
    
    internal_error = require_internal_service()
    if internal_error:
        return internal_error

    recipes = list_recipes_service(user)
    return jsonify(recipes)  


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    user = getattr(request, "user", None)
    body, status = get_recipe_service(recipe_id, user)
    return jsonify(body), status 


@recipes_bp.get("/count")
def get_recipes_count():
    body, status_code = get_recipes_count_service()
    return body, status_code 


@recipes_bp.post("")
#@token_required 
def create_recipe():
    data = request.get_json(silent=True)
    error = validate_recipe_payload(data)
    if error:
        return jsonify(error), 400

    # user = getattr(request, "user", None)
    # if user is None:
        # return jsonify({"error": "authentication required"}), 401
    try:
        recipe = Recipe(
            title=data["title"],
            ingredients=data["ingredients"],
            instructions=data.get("instructions", ""),
            is_public=data.get("is_public", True),
            owner_id=1, #TEMPORARY HARDCODED OWNER_ID, replace with user["id"] when auth is implemented
        )
        db.session.add(recipe)
        db.session.commit()
        cache.delete("recipes_all") # Invalidate the cache for the list of recipes
    except IntegrityError:  # from sqlalchemy.exc import IntegrityError
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe.to_dict()), 201


@recipes_bp.patch("/<int:recipe_id>")
def update_recipe(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    changed = False

    if "title" in data:
        recipe.title = data["title"]
        changed = True
    if "ingredients" in data:
        recipe.ingredients = data["ingredients"]
        changed = True
    if "instructions" in data:
        recipe.instructions = data["instructions"]
        changed = True
    if "is_public" in data:
        recipe.is_public = bool(data["is_public"])
        changed = True

    if not changed:
        return jsonify({"error": "nothing to update"}), 400

    try:
        db.session.commit()
        cache.delete("recipes_all") # Invalidate the cache for the list of recipes
    except IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe.to_dict())


@recipes_bp.delete("/<int:recipe_id>")
def delete_recipe(recipe_id):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    # if not is_owner_or_admin(recipe):
        # return jsonify({"error": "you can only delete your own recipes"}), 403
    db.session.delete(recipe)
    db.session.commit()
    cache.delete("recipes_all") # Invalidate the cache for the list of recipes
    return "", 204


@recipes_bp.post("/<int:recipe_id>/ratings")
@limiter.limit("3 per minute")  # Limit to 3 requests per minute
def create_rating(recipe_id):
    data = request.get_json(silent=True) or {}
    score = data.get("score")

    if score is None:
        return jsonify({"error": "score is required"}), 400

    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    rating = Rating(score=score, recipe_id=recipe.id)
    db.session.add(rating)
    db.session.commit()

    return jsonify(
        {
            "id": rating.id,
            "score": rating.score,
            "recipe_id": rating.recipe_id,
        }
    ), 201

@recipes_bp.get("/nutrition-async")
async def get_nutrition_async():
    async with httpx.AsyncClient(base_url=current_app.config["SLOW_SERVICE_URL"]) as client:
        t1 = client.get("/nutrition/tomato")
        t2 = client.get("/nutrition/onion")
        t3 = client.get("/nutrition/garlic")
        r1, r2, r3 = await asyncio.gather(t1, t2, t3)

    return jsonify([
        r1.json(),
        r2.json(),
        r3.json(),
    ])

@recipes_bp.route("/async-lab/fetch-recipes-concurrent-with-timeout")
async def fetch_recipes_concurrent_with_timeout_route():
    result = await fetch_recipes_concurrent_with_timeout()
    return jsonify(result)