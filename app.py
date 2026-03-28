from flask import Flask, request, jsonify, render_template
import sqlite3
import os

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "inventory.db")


# ---------- Database setup ----------

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            price    REAL    NOT NULL DEFAULT 0.0,
            category TEXT    NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS update_timestamp
        AFTER UPDATE ON products
        FOR EACH ROW
        BEGIN
            UPDATE products SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
        END
    """)
    # Insert sample data only if table is empty
    cursor.execute("SELECT COUNT(*) FROM products")
    if cursor.fetchone()[0] == 0:
        sample_products = [
            ('MacBook Pro 14"',    15,  1999.99, 'Electronics'),
            ('Wireless Mouse',     42,    29.99, 'Electronics'),
            ('USB-C Hub',           3,    49.99, 'Electronics'),
            ('Noise Cancelling Headphones', 9, 299.99, 'Electronics'),
            ('Mechanical Keyboard', 0,   119.99, 'Electronics'),
            ('Standing Desk',       8,   349.99, 'Office Supplies'),
            ('Ergonomic Chair',     2,   499.99, 'Office Supplies'),
            ('Sticky Notes Pack', 120,     4.99, 'Office Supplies'),
            ('Desk Lamp LED',       7,    39.99, 'Office Supplies'),
            ('Blue T-Shirt (M)',   35,    24.99, 'Clothing'),
            ('Running Shoes (10)',  5,    89.99, 'Clothing'),
            ('Winter Jacket',       1,   149.99, 'Clothing'),
            ('Greek Yogurt 6-pack',18,     8.99, 'Food'),
            ('Protein Bars (12)',   4,    24.99, 'Food'),
            ('Coffee Beans 1kg',   22,    14.99, 'Food'),
        ]
        cursor.executemany(
            "INSERT INTO products (name, quantity, price, category) VALUES (?, ?, ?, ?)",
            sample_products
        )
    conn.commit()
    conn.close()


def row_to_dict(row):
    return {
        "id":         row["id"],
        "name":       row["name"],
        "quantity":   row["quantity"],
        "price":      row["price"],
        "category":   row["category"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


# ---------- Frontend ----------

@app.route("/")
def index():
    return render_template("index.html")


# ---------- API ----------

@app.route("/api/products", methods=["GET"])
def list_products():
    conn = get_db()
    rows = conn.execute("SELECT * FROM products ORDER BY created_at DESC").fetchall()
    conn.close()
    return jsonify([row_to_dict(r) for r in rows])


@app.route("/api/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    if row is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(row_to_dict(row))


@app.route("/api/products", methods=["POST"])
def create_product():
    data = request.get_json()
    name     = data.get("name", "").strip()
    quantity = data.get("quantity")
    price    = data.get("price")
    category = data.get("category", "").strip()

    if not name or quantity is None or price is None or not category:
        return jsonify({"error": "name, quantity, price, and category are required"}), 400

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO products (name, quantity, price, category) VALUES (?, ?, ?, ?)",
        (name, int(quantity), float(price), category)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return jsonify(row_to_dict(row)), 201


@app.route("/api/products/<int:product_id>", methods=["PATCH"])
def update_product(product_id):
    conn = get_db()
    existing = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if existing is None:
        conn.close()
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json()
    name     = data.get("name",     existing["name"])
    quantity = data.get("quantity", existing["quantity"])
    price    = data.get("price",    existing["price"])
    category = data.get("category", existing["category"])

    conn.execute(
        "UPDATE products SET name=?, quantity=?, price=?, category=? WHERE id=?",
        (name, int(quantity), float(price), category, product_id)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    return jsonify(row_to_dict(row))


@app.route("/api/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    conn = get_db()
    existing = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if existing is None:
        conn.close()
        return jsonify({"error": "Product not found"}), 404
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return "", 204


# ---------- Run ----------

if __name__ == "__main__":
    init_db()
    print("\n  Inventory Management System")
    print("  Running at: http://127.0.0.1:5000\n")
    app.run(debug=True, use_reloader=False, host="0.0.0.0", port=5000)
