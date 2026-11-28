from app import create_app
from app.db import init_db

app = create_app("testing")

with app.app_context():
    init_db(app)  # creates tables in recipes-test.db (from TestingConfig)

client = app.test_client()

resp_reg = client.post("/register", json={
    "username": "julie_test",
    "email": "julie.test@example.com",
    "password": "secret123",
})
print("register:", resp_reg.status_code, resp_reg.json)

resp_login = client.post("/login", json={
    "username": "julie_test",
    "password": "secret123",
})
print("login:", resp_login.status_code, resp_login.json)