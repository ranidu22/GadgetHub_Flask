"""
Quotation Service – Flask App (Port 5002)
Aggregates quotations from all three distributor services.
Calls each distributor's /distributor/quotations endpoint concurrently
and returns a combined result.
"""

from flask import Flask, request, jsonify
import requests
import concurrent.futures

app = Flask(__name__)

# ──────────────────────────────────────────
# Configuration: Distributor service URLs
# ──────────────────────────────────────────
DISTRIBUTORS = {
    "TechWorld": "http://localhost:5003",
    "ElectroCom": "http://localhost:5004",
    "Gadget Central": "http://localhost:5005",
}


def fetch_quotation(distributor_name: str, url: str, products: list) -> dict:
    """
    Call a single distributor's quotation endpoint.
    Returns the quotation response or an error dict.
    """
    try:
        response = requests.post(
            f"{url}/distributor/quotations",
            json={"products": products},
            timeout=10,
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {
                "distributor": distributor_name,
                "error": f"HTTP {response.status_code}",
                "total_price": 0,
                "available_items": 0,
                "estimated_delivery_days": 999,
            }
    except requests.exceptions.RequestException as e:
        print(f"[Quotation] Error contacting {distributor_name}: {e}")
        return {
            "distributor": distributor_name,
            "error": str(e),
            "total_price": 0,
            "available_items": 0,
            "estimated_delivery_days": 999,
        }


@app.route("/quotations", methods=["POST"])
def get_quotations():
    """
    Aggregates quotations from all 3 distributors.
    Request:  {"products": [{"product_id": "GADG-101", "quantity": 2}]}
    Response: {"quotations": [{distributor quote}, ...]}

    Uses ThreadPoolExecutor for concurrent HTTP calls, demonstrating
    async-like behavior in a SOA system.
    """
    data = request.get_json()
    if not data or "products" not in data:
        return jsonify({"error": "Missing 'products' in request body"}), 400

    products = data["products"]
    quotations = []

    # Call all 3 distributors concurrently using ThreadPoolExecutor
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        future_to_dist = {
            executor.submit(fetch_quotation, name, url, products): name
            for name, url in DISTRIBUTORS.items()
        }

        for future in concurrent.futures.as_completed(future_to_dist):
            dist_name = future_to_dist[future]
            try:
                result = future.result()
                quotations.append(result)
                print(f"[Quotation] Received quote from {dist_name}: "
                      f"£{result.get('total_price', 0)}")
            except Exception as e:
                print(f"[Quotation] Exception from {dist_name}: {e}")
                quotations.append({
                    "distributor": dist_name,
                    "error": str(e),
                    "total_price": 0,
                    "available_items": 0,
                    "estimated_delivery_days": 999,
                })

    # Filter out failed quotations for comparison
    valid_quotations = [q for q in quotations if "error" not in q]
    failed_quotations = [q for q in quotations if "error" in q]

    return jsonify({
        "quotations": quotations,
        "valid_count": len(valid_quotations),
        "failed_count": len(failed_quotations),
        "total_distributors": len(DISTRIBUTORS),
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"service": "QuotationService", "status": "healthy"})


if __name__ == "__main__":
    print("[QuotationService] Starting on port 5002...")
    app.run(port=5002, debug=False)
