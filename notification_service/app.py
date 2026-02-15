"""
Notification Service – Flask App (Port 5006)
Simulates sending customer notifications (email/SMS).
Logs notifications to console and stores them in the database.
"""

from flask import Flask, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "gadgethub.db")


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/notifications/order-confirmation", methods=["POST"])
def send_order_confirmation():
    """
    Sends an order confirmation notification to the customer.
    Request: {
        "order_id": "ORD-001",
        "email": "jane@example.com",
        "customer_name": "Jane Doe",
        "total_amount": 95.98,
        "selected_distributor": "TechWorld",
        "estimated_delivery": 5,
        "items": [...]
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing request body"}), 400

    order_id = data.get("order_id", "unknown")
    email = data.get("email", "unknown@email.com")
    customer_name = data.get("customer_name", "Customer")
    total = data.get("total_amount", 0)
    distributor = data.get("selected_distributor", "Unknown")
    eta = data.get("estimated_delivery", 0)
    items = data.get("items", [])

    # Build notification message
    item_list = ", ".join(
        [f"{it.get('product_name', 'Item')} x{it.get('quantity', 1)}" for it in items]
    )

    message = (
        f"Dear {customer_name},\n\n"
        f"Your order {order_id} has been confirmed!\n"
        f"Items: {item_list}\n"
        f"Total: £{total:.2f}\n"
        f"Distributor: {distributor}\n"
        f"Estimated Delivery: {eta} day(s)\n\n"
        f"Thank you for shopping with The Gadget Hub!"
    )

    # Simulate sending email (print to console)
    print("=" * 50)
    print(f"[NOTIFICATION] Sending email to: {email}")
    print(f"[NOTIFICATION] Subject: Order {order_id} Confirmed")
    print(f"[NOTIFICATION] Message:\n{message}")
    print("=" * 50)

    # Save to database
    try:
        conn = get_db()
        conn.execute(
            """INSERT INTO notifications (order_id, email, message, status)
               VALUES (?, ?, ?, ?)""",
            (order_id, email, message, "Sent"),
        )
        conn.commit()
        conn.close()
        print(f"[NOTIFICATION] Saved to database for order {order_id}")
    except Exception as e:
        print(f"[NOTIFICATION] DB error (non-critical): {e}")

    return jsonify({
        "notification_id": f"NOTIF-{order_id}",
        "order_id": order_id,
        "email": email,
        "status": "Sent",
        "sent_at": datetime.now().isoformat(),
        "message_preview": message[:100] + "...",
    })


@app.route("/notifications", methods=["GET"])
def list_notifications():
    """List all sent notifications."""
    try:
        conn = get_db()
        rows = conn.execute(
            "SELECT * FROM notifications ORDER BY sent_at DESC"
        ).fetchall()
        conn.close()
        return jsonify([dict(row) for row in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": "NotificationService", "status": "healthy"})


if __name__ == "__main__":
    print("[NotificationService] Starting on port 5006...")
    app.run(port=5006, debug=False)
