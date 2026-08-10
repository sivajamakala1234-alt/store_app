"""Database setup and product seeding for the mini-store."""

import os
import sqlite3


DATABASE_PATH = os.environ.get("DATABASE_PATH", "store.db")

SAMPLE_PRODUCTS = [
    ("Wireless Mouse", 19.99, "Ergonomic wireless mouse with USB receiver."),
    ("Mechanical Keyboard", 59.99, "RGB backlit mechanical keyboard."),
    ("USB-C Hub", 24.99, "7-in-1 USB-C hub with HDMI and card reader."),
    ("Laptop Stand", 29.99, "Adjustable aluminum laptop stand."),
    ("Webcam 1080p", 34.99, "Full HD webcam with built-in microphone."),
]


def get_connection():
    """Return a new SQLite connection with row access by column name."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the products table and seed it if empty."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM products")
    product_count = cursor.fetchone()[0]

    if product_count == 0:
        cursor.executemany(
            "INSERT INTO products (name, price, description) "
            "VALUES (?, ?, ?)",
            SAMPLE_PRODUCTS,
        )

    connection.commit()
    connection.close()


def get_all_products():
    """Return every product as a list of dict-like Row objects."""
    connection = get_connection()
    products = connection.execute("SELECT * FROM products").fetchall()
    connection.close()
    return products


def get_product_by_id(product_id):
    """Return a single product by its ID, or None if not found."""
    connection = get_connection()
    product = connection.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    connection.close()
    return product
