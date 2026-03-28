# Inventory Management System

Full-stack app built with **Python Flask** + **SQLite**.  
No external database needed — everything runs locally.

---

## Quick Start

### 1. Open folder in VS Code
```
File → Open Folder → select "inventory-app"
```

### 2. Open the terminal
```
Ctrl + `   (backtick)
```

### 3. Create & activate a virtual environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac / Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the app
```bash
python app.py
```

### 6. Open in your browser
```
http://127.0.0.1:5000
```

---

## Project Structure

```
inventory-app/
├── app.py                ← Flask backend + REST API
├── requirements.txt      ← Only one dependency: Flask
├── inventory.db          ← SQLite database (auto-created on first run)
├── templates/
│   └── index.html        ← Full frontend (Bootstrap 5 + Vanilla JS)
└── README.md
```

---

## Features

- View all products in a clean table
- Add new products (name, quantity, price, category)
- Edit existing products
- Delete products with confirmation
- Low stock alert (quantity ≤ 5 highlighted in red)
- Summary stats: total products, low stock count, total value in ₹
- Search / filter products by name or category
- 15 sample products loaded automatically on first run
- Prices displayed in Indian Rupees (₹)

---

## API Endpoints

| Method | Endpoint                 | Description          |
|--------|--------------------------|----------------------|
| GET    | /api/products            | List all products    |
| POST   | /api/products            | Create a product     |
| GET    | /api/products/<id>       | Get one product      |
| PATCH  | /api/products/<id>       | Update a product     |
| DELETE | /api/products/<id>       | Delete a product     |

---

## Notes

- `inventory.db` is created automatically — no setup needed.
- Sample data is inserted only once (when the database is empty).
- Works with Python 3.8 and above (including Python 3.14).
