from helpers import expiry_status
from datetime import date
from flask import Flask, jsonify, request, session, render_template
from database import get_db, init_db
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
app = Flask(__name__)
init_db()
import os
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(32)
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/medicines")
def medicines():
    conn = get_db()
    rows = conn.execute("SELECT * FROM medicines").fetchall()
    conn.close()
    return render_template("medicines.html", medicines=rows, expiry_status=expiry_status)
@app.route("/customers")
def customers():
    conn = get_db()
    rows = conn.execute("SELECT * FROM customers").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])
@app.route("/sales")
def sales():
    conn = get_db()
    rows = conn.execute("SELECT * FROM sales").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route("/sales", methods=["POST"])
def add_sale():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid data"}), 400

    medicine_id = data.get("medicine_id")
    customer_id = data.get("customer_id")
    quantity = data.get("quantity")

    if any(type(v) is not int or v <= 0 for v in
           (medicine_id, customer_id, quantity)):
        return jsonify({"error": "Invalid sale data"}), 400

    conn = get_db()

    try:
        conn.execute("BEGIN IMMEDIATE")

        customer = conn.execute(
            "SELECT id FROM customers WHERE id = ?",
            (customer_id,)
        ).fetchone()

        if customer is None:
            return jsonify({"error": "Customer not found"}), 404

        result = conn.execute(
            "UPDATE medicines SET stock = stock - ? WHERE id = ? AND stock >= ?",
            (quantity, medicine_id, quantity)
        )

        if result.rowcount == 0:
            return jsonify({"error": "Medicine not found or insufficient stock"}), 400

        conn.execute(
            "INSERT INTO sales (medicine_id, customer_id, quantity) VALUES (?, ?, ?)",
            (medicine_id, customer_id, quantity)
        )

        conn.commit()
        return jsonify({"message": "Sale completed successfully"}), 201

    finally:
        conn.close()
@app.route("/medicines", methods=["POST"])
def add_medicine():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid data"}), 400

    name = data.get("name")
    price = data.get("price")
    stock = data.get("stock")
    expiry_date = data.get("expiry_date")

    if expiry_date is not None:
        try:
            expiry_date = date.fromisoformat(expiry_date).isoformat()
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid expiry date"}), 400

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Invalid name"}), 400

    if type(price) not in (int, float) or not 0 < price < float("inf"):
        return jsonify({"error": "Invalid price"}), 400

    if type(stock) is not int or stock < 0:
        return jsonify({"error": "Invalid stock"}), 400

    conn = get_db()

    try:
        conn.execute(
           "INSERT INTO medicines (name, price, stock, expiry_date) VALUES (?, ?, ?, ?)",
(name.strip(), price, stock, expiry_date)
        )
        conn.commit()
        return jsonify({"message": "Medicine added successfully"}), 201
    finally:
        conn.close()
@app.route("/medicines/<int:medicine_id>", methods=["PUT"])
def update_medicine(medicine_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid data"}), 400

    name = data.get("name")
    price = data.get("price")
    stock = data.get("stock")
    expiry_date = data.get("expiry_date")

    if expiry_date is not None:
        try:
            expiry_date = date.fromisoformat(expiry_date).isoformat()
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid expiry date"}), 400
    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Invalid name"}), 400

    if type(price) not in (int, float) or not 0 < price < float("inf"):
        return jsonify({"error": "Invalid price"}), 400

    if type(stock) is not int or stock < 0:
        return jsonify({"error": "Invalid stock"}), 400

    conn = get_db()

    try:
        cursor = conn.execute(
           "UPDATE medicines SET name = ?, price = ?, stock = ?, expiry_date = ? WHERE id = ?",
(name.strip(), price, stock, expiry_date, medicine_id)
        )
        if cursor.rowcount == 0:
            return jsonify({"error": "Medicine not found"}), 404

        conn.commit()
        return jsonify({"message": "Medicine updated successfully"}), 200
    finally:
        conn.close()
@app.route("/medicines/<int:medicine_id>", methods=["DELETE"])
def delete_medicine(medicine_id):
    conn = get_db()
    try:
        cursor = conn.execute(
            "DELETE FROM medicines WHERE id = ?", (medicine_id,)
        )
        if cursor.rowcount == 0:
            return jsonify({"error": "Medicine not found"}), 404
        conn.commit()
        return jsonify({"message": "Medicine deleted"}), 200
    except sqlite3.IntegrityError:
        conn.rollback()
        return jsonify({"error": "Medicine has related records"}), 409
    finally:
        conn.close()
@app.route("/customers", methods=["POST"])
def add_customer():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid data"}), 400

    name = data.get("name")
    phone = data.get("phone")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Invalid name"}), 400

    if phone is not None and not isinstance(phone, str):
        return jsonify({"error": "Invalid phone"}), 400

    conn = get_db()

    try:
        conn.execute(
            "INSERT INTO customers (name, phone) VALUES (?, ?)",
            (name.strip(), phone)
        )
        conn.commit()
        return jsonify({"message": "Customer added successfully"}), 201
    finally:
        conn.close()
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "Invalid username"}), 400

    if not isinstance(password, str) or len(password) < 8:
        return jsonify({"error": "Invalid password"}), 400

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username.strip(), generate_password_hash(password))
        )
        conn.commit()
        return jsonify({"message": "User registered"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already exists"}), 409
    finally:
        conn.close()


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "Invalid data"}), 400

    conn = get_db()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username.strip(),)
        ).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            return jsonify({"message": "Login successful"})

        return jsonify({"error": "Invalid credentials"}), 401
    finally:
        conn.close()
@app.before_request
def require_login():
       if request.endpoint in ("medicines", "customers", "sales",
                            "add_medicine", "add_customer", "add_sale",
                            "update_medicine", "delete_medicine"):
        if "user_id" not in session:
            return jsonify({"error": "Login required"}), 401


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})
@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")
@app.route("/register", methods=["GET"])
def register_page():
    return render_template("register.html")
if __name__ == "__main__":
     app.run(debug=False)