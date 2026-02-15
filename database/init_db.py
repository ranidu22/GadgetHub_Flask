"""
Database initialization script for The Gadget Hub.
Creates SQLite tables: products, orders, order_items, distributor_inventory, notifications.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "gadgethub.db")


def get_connection():
    """Get a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    """Create all tables and seed initial data."""
    conn = get_connection()
    cursor = conn.cursor()

    # ──────────────────────────────────────────
    # Create Tables
    # ──────────────────────────────────────────

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            base_price REAL NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            total_amount REAL DEFAULT 0,
            selected_distributor TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            product_id TEXT NOT NULL,
            product_name TEXT,
            quantity INTEGER NOT NULL,
            unit_price REAL,
            distributor_name TEXT,
            FOREIGN KEY (order_id) REFERENCES orders(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS distributor_inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            distributor_name TEXT NOT NULL,
            product_id TEXT NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0,
            price REAL NOT NULL,
            eta_days INTEGER NOT NULL DEFAULT 3,
            UNIQUE(distributor_name, product_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'Sent',
            FOREIGN KEY (order_id) REFERENCES orders(id)
        )
    """)

    # ──────────────────────────────────────────
    # Seed Products
    # ──────────────────────────────────────────
    products = [
        ("GADG-101", "Wireless Earbuds Pro", "Premium wireless earbuds with ANC", 49.99),
        ("GADG-102", "Bluetooth Speaker X", "Portable waterproof speaker", 79.99),
        ("GADG-103", "USB-C Hub Adapter", "7-in-1 USB-C hub", 29.99),
        ("GADG-104", "Mechanical Keyboard RGB", "Cherry MX switches, RGB backlit", 149.99),
        ("GADG-205", "Smart Watch Ultra", "GPS, heart rate, 5ATM waterproof", 199.99),
        ("GADG-206", "Fitness Tracker Band", "Step counter, sleep tracker", 89.99),
        ("GADG-301", "Portable Charger 20000mAh", "Fast charging power bank", 59.99),
    ]

    for p in products:
        cursor.execute(
            "INSERT OR IGNORE INTO products (id, name, description, base_price) VALUES (?, ?, ?, ?)",
            p,
        )

    # ──────────────────────────────────────────
    # Seed Distributor Inventory (each distributor has different prices/stock/ETA)
    # ──────────────────────────────────────────
    inventory = [
        # TechWorld – generally cheapest but slower delivery
        ("TechWorld", "GADG-101", 20, 42.99, 5),
        ("TechWorld", "GADG-102", 15, 69.99, 4),
        ("TechWorld", "GADG-103", 30, 24.99, 3),
        ("TechWorld", "GADG-104", 8, 129.99, 6),
        ("TechWorld", "GADG-205", 5, 179.99, 7),
        ("TechWorld", "GADG-206", 25, 74.99, 4),
        ("TechWorld", "GADG-301", 18, 49.99, 5),
        # ElectroCom – mid-priced, fastest delivery
        ("ElectroCom", "GADG-101", 12, 47.99, 1),
        ("ElectroCom", "GADG-102", 10, 74.99, 2),
        ("ElectroCom", "GADG-103", 25, 27.99, 1),
        ("ElectroCom", "GADG-104", 6, 139.99, 2),
        ("ElectroCom", "GADG-205", 3, 189.99, 2),
        ("ElectroCom", "GADG-206", 20, 84.99, 1),
        ("ElectroCom", "GADG-301", 14, 54.99, 2),
        # Gadget Central – most stock, moderate prices/delivery
        ("Gadget Central", "GADG-101", 50, 45.99, 3),
        ("Gadget Central", "GADG-102", 40, 72.99, 3),
        ("Gadget Central", "GADG-103", 60, 26.99, 2),
        ("Gadget Central", "GADG-104", 20, 134.99, 4),
        ("Gadget Central", "GADG-205", 10, 184.99, 3),
        ("Gadget Central", "GADG-206", 35, 79.99, 3),
        ("Gadget Central", "GADG-301", 30, 52.99, 3),
    ]

    for inv in inventory:
        cursor.execute(
            """INSERT OR IGNORE INTO distributor_inventory
               (distributor_name, product_id, stock, price, eta_days)
               VALUES (?, ?, ?, ?, ?)""",
            inv,
        )

    conn.commit()
    conn.close()
    print(f"[DB] Database initialized at {DB_PATH}")
    print(f"[DB] Seeded {len(products)} products and {len(inventory)} inventory records")


if __name__ == "__main__":
    init_database()
