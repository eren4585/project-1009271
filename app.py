from flask import Flask, jsonify, request
from database import get_db
app = Flask(__name__)
@app.route("/")
def home():
    return "Welcome to the pharmacy app"

@app.route("/medicines")
def medicines():
    conn = get_db()
    rows = conn.execute("SELECT * FROM medicines").fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])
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

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Invalid name"}), 400

    if type(price) not in (int, float) or not 0 < price < float("inf"):
        return jsonify({"error": "Invalid price"}), 400

    if type(stock) is not int or stock < 0:
        return jsonify({"error": "Invalid stock"}), 400

    conn = get_db()

    try:
        conn.execute(
            "INSERT INTO medicines (name, price, stock) VALUES (?, ?, ?)",
            (name.strip(), price, stock)
        )
        conn.commit()
        return jsonify({"message": "Medicine added successfully"}), 201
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

if __name__ == "__main__":
     app.run(debug=True)