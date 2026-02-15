"""
The Gadget Hub – Web Client (Port 7860)
Modern white-themed Flask web UI for the SOC demo.
Communicates with Order Service via REST API.
"""

from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), "templates"),
    static_folder=os.path.join(os.path.dirname(__file__), "static"),
)

ORDER_SERVICE_URL = "http://localhost:5001"

PRODUCTS = [
    {"id": "GADG-101", "name": "Wireless Earbuds Pro", "price": 14999.00, "icon": "headphones", "category": "Audio"},
    {"id": "GADG-102", "name": "Bluetooth Speaker X", "price": 23999.00, "icon": "speaker", "category": "Audio"},
    {"id": "GADG-103", "name": "USB-C Hub Adapter", "price": 8999.00, "icon": "usb", "category": "Accessories"},
    {"id": "GADG-104", "name": "Mechanical Keyboard RGB", "price": 44999.00, "icon": "keyboard", "category": "Peripherals"},
    {"id": "GADG-205", "name": "Smart Watch Ultra", "price": 59999.00, "icon": "watch", "category": "Wearables"},
    {"id": "GADG-206", "name": "Fitness Tracker Band", "price": 26999.00, "icon": "tracker", "category": "Wearables"},
    {"id": "GADG-301", "name": "Portable Charger 20000mAh", "price": 17999.00, "icon": "battery", "category": "Power"},
]


@app.route("/")
def index():
    return render_template("index.html", products=PRODUCTS)


@app.route("/api/place-order", methods=["POST"])
def place_order():
    """Proxy endpoint — forwards order to Order Service."""
    data = request.get_json()
    try:
        resp = requests.post(
            f"{ORDER_SERVICE_URL}/orders",
            json=data,
            timeout=30,
        )
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Cannot connect to Order Service. Make sure all services are running."}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/orders", methods=["GET"])
def list_orders():
    """Proxy endpoint — fetches orders from Order Service."""
    try:
        resp = requests.get(f"{ORDER_SERVICE_URL}/orders", timeout=10)
        return jsonify(resp.json()), resp.status_code
    except requests.exceptions.ConnectionError:
        return jsonify({"error": "Cannot connect to Order Service."}), 503
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    print("[Web Client] Starting on http://localhost:8080 ...")
    app.run(port=8080, debug=True)
