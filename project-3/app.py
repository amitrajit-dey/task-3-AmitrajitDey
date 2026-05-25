import os
from flask import Flask, request, jsonify, render_template
from database import init_db, get_db_connection
import sqlite3

BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR   = os.path.join(BASE_DIR, "templates")
STATIC_DIR     = os.path.join(BASE_DIR, "static")

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)

init_db()

@app.route("/")
def dashboard():
    return render_template("index.html")


@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()

    required = ["name", "email", "age"]
    for field in required:
        if not data or field not in data or not str(data[field]).strip():
            return jsonify({"error": f"'{field}' is required and cannot be empty."}), 400

    name  = data["name"].strip()
    email = data["email"].strip().lower()
    age   = data["age"]
    role  = data.get("role", "user").strip()

    if not isinstance(age, int) or age < 18:
        return jsonify({"error": "Age must be an integer >= 18."}), 400

    conn = get_db_connection()
    try:
        conn.execute(
            "INSERT INTO users (name, email, age, role) VALUES (?, ?, ?, ?)",
            (name, email, age, role)
        )
        conn.commit()
        user_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return jsonify(dict(user)), 201

    except sqlite3.IntegrityError:
        return jsonify({"error": f"Email '{email}' already exists. Must be unique."}), 409

    finally:
        conn.close()



@app.route("/users", methods=["GET"])
def get_all_users():
    conn  = get_db_connection()
    users = conn.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([dict(u) for u in users]), 200



@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if not user:
        return jsonify({"error": f"User with id {user_id} not found."}), 404
    return jsonify(dict(user)), 200

@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body cannot be empty."}), 400

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        return jsonify({"error": f"User with id {user_id} not found."}), 404

    name  = data.get("name",  user["name"]).strip()
    email = data.get("email", user["email"]).strip().lower()
    age   = data.get("age",   user["age"])
    role  = data.get("role",  user["role"]).strip()

    if not isinstance(age, int) or age < 18:
        conn.close()
        return jsonify({"error": "Age must be an integer >= 18."}), 400

    try:
        conn.execute(
            "UPDATE users SET name=?, email=?, age=?, role=? WHERE id=?",
            (name, email, age, role, user_id)
        )
        conn.commit()
        updated = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return jsonify(dict(updated)), 200

    except sqlite3.IntegrityError:
        return jsonify({"error": f"Email '{email}' already exists. Must be unique."}), 409

    finally:
        conn.close()



@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        return jsonify({"error": f"User with id {user_id} not found."}), 404

    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": f"User {user_id} deleted successfully."}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
