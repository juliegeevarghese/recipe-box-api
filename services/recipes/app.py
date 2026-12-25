from flask import Flask, jsonify 

app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify({"service": "recipes", "status": "ok"}), 200

@app.get("/recipes")
def list_recipes():
    return jsonify([
        {"id": 1, "title": "Test Recipe 1"},
        {"id": 2, "title": "Test Recipe 2"},
    ]), 200

if __name__ == "__main__":
    app.run(port=5002)