from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import hashlib
import jwt
import datetime
from functools import wraps

app = Flask(__name__)
CORS(app) 

app.config['SECRET_KEY'] = 'supersecretkey123'

def init_db():
    conn = sqlite3.connect('elearning.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    branch TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')
    conn.commit()
    conn.close()

def hash_password(pwd):
    return hashlib.sha256(pwd.encode()).hexdigest()

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    branch = data.get("branch")

    if not all([name, email, password, branch]):
        return jsonify({"error": "All fields are required"}), 400

    conn = sqlite3.connect("elearning.db")
    c = conn.cursor()

    try:
        c.execute("INSERT INTO users (name, email, password, branch) VALUES (?, ?, ?, ?)",
                  (name, email, hash_password(password), branch))
        conn.commit()
        return jsonify({"message": "User registered successfully!"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 400
    finally:
        conn.close()


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    conn = sqlite3.connect("elearning.db")
    c = conn.cursor()
    c.execute("SELECT id, name, email, branch, password FROM users WHERE email = ?", (email,))
    user = c.fetchone()
    conn.close()

    if user and user[/;./4] == hash_password(password):
        token = jwt.encode({
            "user_id": user[0],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)
        }, app.config["SECRET_KEY"], algorithm="HS256")

        return jsonify({
            "token": token,
            "user": {
                "id": user[0],
                "name": user[1],
                "email": user[2],
                "branch": user[3]
            }
        }), 200
    else:
        return jsonify({"error": "Invalid credentials"}), 401


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    init_db()
    print("✅ Database initialized successfully!")
    app.run(debug=True, port=5000)
