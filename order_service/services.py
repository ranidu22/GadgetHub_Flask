"""
Business logic for the Order Service.
Contains the comparison algorithm and order orchestration.
Separation of Concerns: routes.py handles HTTP, services.py handles logic.
"""

import requests
from . import config


def get_quotations(products: list) -> dict:
    """
    Call the Quotation Service to get quotes from all distributors.
    Demonstrates service-to-service communication via REST.
    """
    try:
        response = requests.post(
            f"{config.QUOTATION_SERVICE_URL}/quotations",
            json={"products": products},
            timeout=15,
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {"quotations": [], "error": f"HTTP {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"quotations": [], "error": str(e)}


def compare_quotations(quotations: list) -> dict:
    """
    Weighted comparison algorithm to select the best distributor.
    Criteria weights:
      - Price:        50% (lower is better)
      - Delivery:     30% (fewer days is better)
      - Availability: 20% (more items available is better)

    Returns the best quotation with scores for all distributors.
    """
    if not quotations:
        return {"error": "No quotations to compare"}

    # Filter out error quotations
    valid = [q for q in quotations if "error" not in q and q.get("total_price", 0) > 0]
    if not valid:
        return {"error": "No valid quotations received from distributors"}

    # Find min/max for normalisation
    prices = [q["total_price"] for q in valid]
    deliveries = [q["estimated_delivery_days"] for q in valid]
    availabilities = [q["available_items"] for q in valid]

    min_price, max_price = min(prices), max(prices)
    min_delivery, max_delivery = min(deliveries), max(deliveries)
    min_avail, max_avail = min(availabilities), max(availabilities)

    # Calculate weighted score for each distributor
    scored = []
    for q in valid:
        # Normalise each factor to 0–100 range
        # Price: lower is better → invert
        if max_price != min_price:
            price_score = (1 - (q["total_price"] - min_price) / (max_price - min_price)) * 100
        else:
            price_score = 100

        # Delivery: fewer days is better → invert
        if max_delivery != min_delivery:
            delivery_score = (1 - (q["estimated_delivery_days"] - min_delivery) / (max_delivery - min_delivery)) * 100
        else:
            delivery_score = 100

        # Availability: more is better
        if max_avail != min_avail:
            avail_score = ((q["available_items"] - min_avail) / (max_avail - min_avail)) * 100
        else:
            avail_score = 100

        # Weighted total: Price 50%, Delivery 30%, Availability 20%
        total_score = round(
            price_score * 0.50 + delivery_score * 0.30 + avail_score * 0.20, 1
        )

        scored.append({
            **q,
            "price_score": round(price_score, 1),
            "delivery_score": round(delivery_score, 1),
            "availability_score": round(avail_score, 1),
            "total_score": total_score,
        })

    # Sort by score descending
    scored.sort(key=lambda x: x["total_score"], reverse=True)
    best = scored[0]

    return {
        "best_distributor": best["distributor"],
        "best_quotation": best,
        "all_quotations": scored,
        "selection_reason": (
            f"{best['distributor']} selected with score {best['total_score']}/100 "
            f"(Price: £{best['total_price']:.2f}, "
            f"Delivery: {best['estimated_delivery_days']} days, "
            f"Availability: {best['available_items']}/{best['total_items']} items)"
        ),
    }


def place_distributor_order(distributor_name: str, order_id: str, products: list) -> dict:
    """
    Place the order with the selected distributor.
    Calls the distributor's /distributor/orders endpoint.
    """
    url = config.DISTRIBUTOR_URLS.get(distributor_name)
    if not url:
        return {"error": f"Unknown distributor: {distributor_name}"}

    try:
        response = requests.post(
            f"{url}/distributor/orders",
            json={"order_id": order_id, "products": products},
            timeout=10,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def send_notification(notification_data: dict) -> dict:
    """
    Call the Notification Service to send order confirmation.
    """
    try:
        response = requests.post(
            f"{config.NOTIFICATION_SERVICE_URL}/notifications/order-confirmation",
            json=notification_data,
            timeout=10,
        )
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"[OrderService] Notification failed (non-critical): {e}")
        return {"error": str(e)}
