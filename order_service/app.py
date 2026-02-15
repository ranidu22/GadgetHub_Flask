"""
Order Service – Flask App (Port 5001)
The main orchestrating service for The Gadget Hub.

Order Workflow:
  1. Customer submits order → POST /orders
  2. Order Service calls Quotation Service → get quotes from 3 distributors
  3. Comparison algorithm selects best distributor (weighted scoring)
  4. Places order with selected distributor
  5. Saves order + items to SQLite database
  6. Sends notification via Notification Service
"""

from flask import Flask, request, jsonify
import sqlite3
import uuid
import sys
import os
from datetime import datetime

# Ensure project root is on sys.path so 'order_service' package can be found
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import business logic (separation of concerns)
from order_service.services import (
    get_quotations,
    compare_quotations,
    place_distributor_order,
    send_notification,
)
from order_service.config import DB_PATH

app = Flask(__name__)


def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@app.route("/orders", methods=["POST"])
def create_order():
    """
    Full order orchestration endpoint.
    Demonstrates the complete SOA workflow:
      1. Validate input
      2. Call Quotation Service (which calls 3 distributors)
      3. Compare quotations using weighted algorithm
      4. Place order with best distributor
      5. Save to database
      6. Send notification

    Request: {
        "customer_name": "Jane Doe",
        "customer_email": "jane@example.com",
        "items": [
            {"product_id": "GADG-101", "product_name": "Wireless Earbuds Pro", "quantity": 2},
            {"product_id": "GADG-205", "product_name": "Smart Watch Ultra", "quantity": 1}
        ]
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Missing request body"}), 400

    customer_name = data.get("customer_name", "")
    customer_email = data.get("customer_email", "")
    items = data.get("items", [])

    # Validate input
    if not customer_name or not customer_email:
        return jsonify({"error": "customer_name and customer_email are required"}), 400
    if not items:
        return jsonify({"error": "At least one item is required"}), 400

    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    print(f"\n[OrderService] ═══ New Order {order_id} ═══")
    print(f"[OrderService] Customer: {customer_name} ({customer_email})")
    print(f"[OrderService] Items: {len(items)}")

    # ───── Step 1: Get quotations from all distributors ─────
    print("[OrderService] Step 1: Requesting quotations...")
    products = [
        {"product_id": it["product_id"], "quantity": it.get("quantity", 1)}
        for it in items
    ]
    quotation_result = get_quotations(products)

    if "error" in quotation_result:
        return jsonify({
            "error": "Failed to get quotations",
            "details": quotation_result["error"],
        }), 503

    quotations = quotation_result.get("quotations", [])
    print(f"[OrderService] Received {len(quotations)} quotations")

    # ───── Step 2: Compare quotations ─────
    print("[OrderService] Step 2: Comparing quotations...")
    comparison = compare_quotations(quotations)

    if "error" in comparison:
        return jsonify({
            "error": "Comparison failed",
            "details": comparison["error"],
        }), 500

    best_distributor = comparison["best_distributor"]
    best_quotation = comparison["best_quotation"]
    print(f"[OrderService] Best distributor: {best_distributor} "
          f"(Score: {best_quotation['total_score']})")

    # ───── Step 3: Place order with best distributor ─────
    print(f"[OrderService] Step 3: Placing order with {best_distributor}...")
    dist_result = place_distributor_order(best_distributor, order_id, products)
    print(f"[OrderService] Distributor order: {dist_result.get('distributor_order_id', 'N/A')}")

    # ───── Step 4: Save to database ─────
    print("[OrderService] Step 4: Saving to database...")
    total_amount = best_quotation["total_price"]
    try:
        conn = get_db()
        conn.execute(
            """INSERT INTO orders (id, customer_name, customer_email, status,
               total_amount, selected_distributor, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (order_id, customer_name, customer_email, "Confirmed",
             total_amount, best_distributor, datetime.now().isoformat()),
        )

        for item in items:
            # Get the unit price from the best quotation
            unit_price = 0
            if "items" in best_quotation:
                for q_item in best_quotation["items"]:
                    if q_item["product_id"] == item["product_id"]:
                        unit_price = q_item.get("unit_price", 0)
                        break

            conn.execute(
                """INSERT INTO order_items (order_id, product_id, product_name,
                   quantity, unit_price, distributor_name)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (order_id, item["product_id"], item.get("product_name", ""),
                 item.get("quantity", 1), unit_price, best_distributor),
            )

        conn.commit()
        conn.close()
        print(f"[OrderService] Saved order {order_id} to database")
    except Exception as e:
        print(f"[OrderService] DB error: {e}")
        return jsonify({"error": f"Database error: {str(e)}"}), 500

    # ───── Step 5: Send notification ─────
    print("[OrderService] Step 5: Sending notification...")
    notif_result = send_notification({
        "order_id": order_id,
        "email": customer_email,
        "customer_name": customer_name,
        "total_amount": total_amount,
        "selected_distributor": best_distributor,
        "estimated_delivery": best_quotation.get("estimated_delivery_days", 0),
        "items": items,
    })

    print(f"[OrderService] ═══ Order {order_id} Complete ═══\n")

    # ───── Return full response ─────
    return jsonify({
        "order_id": order_id,
        "customer_name": customer_name,
        "customer_email": customer_email,
        "status": "Confirmed",
        "total_amount": round(total_amount, 2),
        "selected_distributor": best_distributor,
        "estimated_delivery_days": best_quotation.get("estimated_delivery_days", 0),
        "items": items,
        "comparison": {
            "selection_reason": comparison["selection_reason"],
            "all_quotations": comparison["all_quotations"],
        },
        "distributor_order": dist_result,
        "notification": notif_result,
        "created_at": datetime.now().isoformat(),
    }), 201


@app.route("/orders/<order_id>", methods=["GET"])
def get_order(order_id):
    """
    Retrieve an order by ID from the database.
    """
    try:
        conn = get_db()
        order = conn.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ).fetchone()

        if not order:
            conn.close()
            return jsonify({"error": f"Order {order_id} not found"}), 404

        items = conn.execute(
            "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
        ).fetchall()

        notifications = conn.execute(
            "SELECT * FROM notifications WHERE order_id = ?", (order_id,)
        ).fetchall()

        conn.close()

        return jsonify({
            "order": dict(order),
            "items": [dict(item) for item in items],
            "notifications": [dict(n) for n in notifications],
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/orders", methods=["GET"])
def list_orders():
    """List all orders from the database."""
    try:
        conn = get_db()
        orders = conn.execute(
            "SELECT * FROM orders ORDER BY created_at DESC"
        ).fetchall()
        conn.close()
        return jsonify([dict(o) for o in orders])
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": "OrderService", "status": "healthy"})


if __name__ == "__main__":
    # Initialize database before starting
    from database.init_db import init_database
    init_database()

    print("[OrderService] Starting on port 5001...")
    app.run(port=5001, debug=True)
