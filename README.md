# Recipe Box API

A small, working Flask + SQLite API for keeping recipes. Full CRUD, clean
status codes - and **no authentication at all**. Anyone who can reach it can
read, change, or delete anything. In BE104 you fix that: real users, hashed
passwords, JSON Web Tokens, ownership rules, and middleware.

## Run it

```bash
python init_db.py
python wsgi.py
```

Requires Python 3.10+ and Flask (`pip install -r requirements.txt`).

## Notes 

- Refactored the app to use a Flask application factory so the same codebase can create multiple independently configured app instances instead of relying on a single global app object.

## Try it

```
curl http://127.0.0.1:5000/recipes
curl http://127.0.0.1:5000/recipes/1
curl -X POST http://127.0.0.1:5000/recipes -H "Content-Type: application/json" \
     -d '{"title": "Toast", "ingredients": "bread"}'
curl -X DELETE http://127.0.0.1:5000/recipes/1
```

## Endpoints

| Method | Path | Success | Errors |
|---|---|---|---|
| GET | /recipes | 200 | |
| GET | /recipes/&lt;id&gt; | 200 | 404 |
| POST | /recipes | 201 | 400 bad body · 409 duplicate title |
| PATCH | /recipes/&lt;id&gt; | 200 | 400 · 404 · 409 |
| DELETE | /recipes/&lt;id&gt; | 204 | 404 |

`is_public` is stored on every recipe but nothing enforces it yet - by the end
of Unit 3, private recipes will only be visible to their owners.
Course: Authentication, Authorization, and Middleware



## Gateway service (`gateway.py`)

The project includes a separate **gateway service**.  
The gateway does **not** own data — it just calls the existing app and combines results.

### How to run

From the project root:

```bash
# Terminal 1: main app (users + recipes)
python app.py    # runs on http://localhost:5000

# Terminal 2: gateway service
python gateway.py    # runs on http://localhost:5001
Endpoints (gateway)

1. Health check
Http
GET http://localhost:5001/health
Response:

Json
{"status": "ok"}
Used to confirm the gateway is running.

2. Login pass-through
Http
POST http://localhost:5001/login
Content-Type: application/json

{
  "username": "...",
  "password": "..."
}
Behavior:


Forwards the body to http://localhost:5000/login (main app).
Returns exactly the JSON and status code from the main app.
The gateway itself does not create tokens; it just passes the login through.
3. /me — composed user + recipes
Http
GET http://localhost:5001/me
Authorization: Bearer <JWT>
Behavior:


Reads the Authorization header from the client.
Sends two concurrent internal requests using httpx + asyncio.gather:
GET http://localhost:5000/me → current user info (main app)
GET http://localhost:5000/recipes → recipes visible to that user (main app)
Each internal call has its own timeout (e.g. timeout=2.0 seconds).
Combines the results into a single JSON response.

Response shape:

Json
{
  "user": { ... } or null,
  "recipes": [ ... ] or null,
  "status": "ok" | "partial",
  "missing": ["user"] | ["recipes"] | ["user", "recipes"]   // optional
}
Examples:


If both internal calls succeed:

Json
{
  "user": {"id": 2, "username": "julie_test", "role": "user"},
  "recipes": [ ... ],
  "status": "ok"
}
If /me succeeds but /recipes fails or times out:

Json
{
  "user": {"id": 2, "username": "julie_test", "role": "user"},
  "recipes": null,
  "status": "partial",
  "missing": ["recipes"]
}
This makes the availability vs completeness trade-off explicit:


The gateway still returns whatever data it has (availability).
It clearly marks which part is missing in the missing field (reduced completeness).