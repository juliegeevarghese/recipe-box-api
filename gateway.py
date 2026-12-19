from flask import Flask, request, jsonify
import httpx
import asyncio

app = Flask(__name__)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/login")
async def gateway_login():
    data = await request.get_json()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "http://localhost:5001/login",  # users service
            json=data,
        )
    return jsonify(resp.json()), resp.status_code

@app.get("/me")
async def gateway_me():
    user_auth = request.headers.get("Authorization", "")

    users_url = "http://localhost:5000/me"        # main app user endpoint
    recipes_url = "http://localhost:5000/recipes" # main app recipes endpoint

    async with httpx.AsyncClient() as client:
        users_task = client.get(
            users_url,
            headers={"Authorization": user_auth},
            timeout=2.0,
        )
        recipes_task = client.get(
            recipes_url,
            headers={"Authorization": user_auth},
            timeout=2.0,
        )

        users_resp, recipes_resp = await asyncio.gather(
            users_task,
            recipes_task,
            return_exceptions=True,
        )

    result = {
        "user": None,
        "recipes": None,
        "status": "ok",
        "missing": [],
    }

    # users result
    if isinstance(users_resp, Exception) or getattr(users_resp, "status_code", 500) >= 500:
        result["status"] = "partial"
        result["missing"].append("user")
    else:
        result["user"] = users_resp.json()

    # recipes result
    if isinstance(recipes_resp, Exception) or getattr(recipes_resp, "status_code", 500) >= 500:
        result["status"] = "partial"
        result["missing"].append("recipes")
    else:
        result["recipes"] = recipes_resp.json()

    if not result["missing"]:
        result.pop("missing")

    return jsonify(result), 200

if __name__ == "__main__":
    app.run(port=5001)  # gateway service runs on port 5001