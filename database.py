
import sqlite3
from pathlib import Path
from config import DATABASE_PATH

Path(DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)


def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS suppliers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact TEXT,
        email TEXT,
        phone TEXT,
        address TEXT
    );

    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        sku TEXT UNIQUE NOT NULL,
        category TEXT,
        price REAL DEFAULT 0,
        quantity INTEGER DEFAULT 0,
        supplier_id INTEGER,
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id)
    );

    CREATE TABLE IF NOT EXISTS purchase_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        supplier_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        total REAL,
        status TEXT DEFAULT 'Pending',
        order_date TEXT,
        FOREIGN KEY(supplier_id) REFERENCES suppliers(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    );

    CREATE TABLE IF NOT EXISTS sales_orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT,
        product_id INTEGER,
        quantity INTEGER,
        total REAL,
        status TEXT DEFAULT 'Pending',
        order_date TEXT,
        FOREIGN KEY(product_id) REFERENCES products(id)
    );

    CREATE TABLE IF NOT EXISTS deliveries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_type TEXT,
        order_id INTEGER,
        tracking_number TEXT,
        delivery_address TEXT,
        status TEXT DEFAULT 'Processing',
        delivery_date TEXT
    );
    """)

    conn.commit()
    conn.close()


def execute(query, values=()):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, values)
    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id


def fetch_all(query, values=()):
    conn = get_connection()
    rows = conn.execute(query, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def fetch_one(query, values=()):
    conn = get_connection()
    row = conn.execute(query, values).fetchone()
    conn.close()
    return dict(row) if row else None


def get_suppliers():
    return fetch_all("SELECT * FROM suppliers ORDER BY id DESC")


def get_products():
    return fetch_all("""
        SELECT p.*, s.name AS supplier_name
        FROM products p
        LEFT JOIN suppliers s ON p.supplier_id = s.id
        ORDER BY p.id DESC
    """)


def get_purchase_orders():
    return fetch_all("""
        SELECT po.*, s.name AS supplier_name,
               p.name AS product_name
        FROM purchase_orders po
        LEFT JOIN suppliers s ON po.supplier_id = s.id
        LEFT JOIN products p ON po.product_id = p.id
        ORDER BY po.id DESC
    """)


def get_sales_orders():
    return fetch_all("""
        SELECT so.*, p.name AS product_name
        FROM sales_orders so
        LEFT JOIN products p ON so.product_id = p.id
        ORDER BY so.id DESC
    """)


def get_deliveries():
    return fetch_all("SELECT * FROM deliveries ORDER BY id DESC")


def update_stock(product_id, quantity):
    execute(
        "UPDATE products SET quantity = quantity + ? WHERE id = ?",
        (quantity, product_id)
    )
