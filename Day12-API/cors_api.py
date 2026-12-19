from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)

# Comment out the next line and restart Flask to disable CORS.
CORS(app, resources={r"^/api/greet$": {"origins": "http://127.0.0.1:8000"}})


@app.get("/api/greet")
def greet():
    name = request.args.get("name", "").strip() or "Guest"
    return jsonify(message=f"Hello, {name}!")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

