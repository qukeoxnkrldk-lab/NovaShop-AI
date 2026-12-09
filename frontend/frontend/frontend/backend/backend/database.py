
import sqlite3
import json
from pathlib import Path

from backend.products import PRODUCTS

DB_PATH = Path(__file__).with_name("shop.db")


def connect():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price INTEGER NOT NULL,
                stock INTEGER NOT NULL,
                image TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                items TEXT NOT NULL,
                total INTEGER NOT NULL,
                status TEXT NOT NULL
            )
        """)

        for product in PRODUCTS:
            db.execute("""
                INSERT OR IGNORE INTO products
                (id, name, price, stock, image)
                VALUES (?, ?, ?, ?, ?)
            """, (
                product["id"],
                product["name"],
                product["price"],
                product["stock"],
                product["image"]
            ))


def get_products():
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM products ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]


def create_order(items):
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")

        total = 0
        order_items = []

        for item in items:
            product = db.execute(
                "SELECT * FROM products WHERE id = ?",
                (item["product_id"],)
            ).fetchone()

            quantity = item["quantity"]

            if not product:
                raise ValueError("محصول پیدا نشد.")

            if quantity > product["stock"]:
                raise ValueError(
                    f"موجودی {product['name']} کافی نیست."
                )

            total += product["price"] * quantity

            order_items.append({
                "product_id": product["id"],
                "name": product["name"],
                "price": product["price"],
                "quantity": quantity
            })

        for item in items:
            db.execute("""
                UPDATE products
                SET stock = stock - ?
                WHERE id = ?
            """, (item["quantity"], item["product_id"]))

        cursor = db.execute("""
            INSERT INTO orders (items, total, status)
            VALUES (?, ?, ?)
        """, (
            json.dumps(order_items, ensure_ascii=False),
            total,
            "pending"
        ))

        return {
            "order_id": cursor.lastrowid,
            "total": total,
            "status": "pending"
        }


def pay_order(order_id):
    with connect() as db:
        cursor = db.execute("""
            UPDATE orders
            SET status = 'paid'
            WHERE id = ? AND status = 'pending'
        """, (order_id,))

        if cursor.rowcount == 0:
            return False

        return True
