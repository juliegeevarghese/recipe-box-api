import sqlite3

from flask import Blueprint, jsonify, request
from app import token_required 
from app.services import validate_recipe_payload, get_recipes_count_service 
from app.db import get_db 

recipes_bp = Blueprint("recipes", __name__)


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

@recipes_bp.get("")
def list_recipes():
    db = get_db()
    user = getattr(request, "user", None) 
    if user is None:
        rows = db.execute(
            "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
        ).fetchall()
    elif user["role"] == "admin":
        rows = db.execute("SELECT * FROM recipes ORDER BY id").fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM recipes WHERE is_public = 1 OR user_id = ? ORDER BY id",
            (user["id"],),
        ).fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    if not row["is_public"]:
        user = getattr(request, "user", None)
    if user is None:
        return jsonify({"error": "authentication required"}), 401
    # for now, just block non-owner (you can refine later)
    if user["id"] != row["user_id"]:
        return jsonify({"error": "this recipe is private"}), 403


@recipes_bp.get("/count")
def get_recipes_count():
    body, status_code = get_recipes_count_service()
    return body, status_code 


@recipes_bp.post("")
@token_required 
def create_recipe():
    data = request.get_json(silent=True)
    error = validate_recipe_payload(data)
    if error:
        return jsonify(error), 400

    user = getattr(request, "user", None)
    if user is None:
        return jsonify({"error": "authentication required"}), 401

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, user_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,
                user["id"],
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201


@recipes_bp.patch("/<int:recipe_id>")
def update_recipe(recipe_id):
    db = get_db()
    row = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    # if not is_owner_or_admin(row):
        # return jsonify({"error": "you can only edit your own recipes"}), 403
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400
    values.append(recipe_id)
    try:
        db.execute(f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values)
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    return jsonify(recipe_to_dict(row))


@recipes_bp.delete("/<int:recipe_id>")
def delete_recipe(recipe_id):
    db = get_db()
    row = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    # if not is_owner_or_admin(row):
        #return jsonify({"error": "you can only delete your own recipes"}), 403
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
    return "", 204