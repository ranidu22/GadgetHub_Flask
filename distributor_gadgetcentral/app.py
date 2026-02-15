"""
Gadget Central Distributor Service – Flask App (Port 5005)
Simulates the Gadget Central distributor.
Highest stock levels, moderate prices and delivery times.
"""

from flask import Flask, request, jsonify

app = Flask(__name__)

# ──────────────────────────────────────────
# Mock inventory for Gadget Central
# Highest stock, moderate prices and delivery (2-4 days)
# ──────────────────────────────────────────
INVENTORY = {
    "GADG-101": {"name": "Wireless Earbuds Pro", "stock": 50, "price": 45.99, "eta_days": 3},
    "GADG-102": {"name": "Bluetooth Speaker X", "stock": 40, "price": 72.99, "eta_days": 3},
    "GADG-103": {"name": "USB-C Hub Adapter", "stock": 60, "price": 26.99, "eta_days": 2},
    "GADG-104": {"name": "Mechanical Keyboard RGB", "stock": 20, "price": 134.99, "eta_days": 4},
    "GADG-205": {"name": "Smart Watch Ultra", "stock": 10, "price": 184.99, "eta_days": 3},
    "GADG-206": {"name": "Fitness Tracker Band", "stock": 35, "price": 79.99, "eta_days": 3},
    "GADG-301": {"name": "Portable Charger 20000mAh", "stock": 30, "price": 52.99, "eta_days": 3},
}

DISTRIBUTOR_NAME = "Gadget Central"


@app.route("/distributor/quotations", methods=["POST"])
def get_quotation():
    """Get price quotes for requested products."""
    data = request.get_json()
    if not data or "products" not in data:
        return jsonify({"error": "Missing 'products' in request body"}), 400

    items = []
    total_price = 0
    max_eta = 0
    available_count = 0

    for product in data["products"]:
        product_id = product.get("product_id", "")
        quantity = product.get("quantity", 1)

        if product_id in INVENTORY:
            inv = INVENTORY[product_id]
            in_stock = inv["stock"] >= quantity
            item_total = inv["price"] * quantity

            items.append({
                "product_id": product_id,
                "product_name": inv["name"],
                "quantity": quantity,
                "unit_price": inv["price"],
                "total_price": round(item_total, 2),
                "in_stock": in_stock,
                "stock_available": inv["stock"],
                "eta_days": inv["eta_days"],
            })

            if in_stock:
                total_price += item_total
                available_count += 1
                max_eta = max(max_eta, inv["eta_days"])
        else:
            items.append({
                "product_id": product_id,
                "product_name": "Unknown",
                "quantity": quantity,
                "unit_price": 0,
                "total_price": 0,
                "in_stock": False,
                "stock_available": 0,
                "eta_days": 0,
            })

    return jsonify({
        "distributor": DISTRIBUTOR_NAME,
        "items": items,
        "total_price": round(total_price, 2),
        "available_items": available_count,
        "total_items": len(items),
        "estimated_delivery_days": max_eta,
    })


@app.route("/distributor/orders", methods=["POST"])
def place_order():
    """Place an order – reserve stock."""
    data = request.get_json()
    if not data or "products" not in data:
        return jsonify({"error": "Missing 'products' in request body"}), 400

    order_id = data.get("order_id", "unknown")
    confirmed_items = []

    for product in data["products"]:
        product_id = product.get("product_id", "")
        quantity = product.get("quantity", 1)

        if product_id in INVENTORY and INVENTORY[product_id]["stock"] >= quantity:
            INVENTORY[product_id]["stock"] -= quantity
            confirmed_items.append({
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": INVENTORY[product_id]["price"],
                "status": "Confirmed",
            })
        else:
            confirmed_items.append({
                "product_id": product_id,
                "quantity": quantity,
                "status": "Out of Stock",
            })

    return jsonify({
        "distributor": DISTRIBUTOR_NAME,
        "distributor_order_id": f"GC-{order_id}",
        "original_order_id": order_id,
        "items": confirmed_items,
        "status": "Confirmed",
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": DISTRIBUTOR_NAME, "status": "healthy"})


if __name__ == "__main__":
    print(f"[{DISTRIBUTOR_NAME}] Starting on port 5005...")
    app.run(port=5005, debug=False)
