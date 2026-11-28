def validate_recipe_payload(data):
    if not data or not data.get("title") or not data.get("ingredients"):
        # return an error *description*, NOT a Flask response
        return {"error": "title and ingredients are required"}
    return None