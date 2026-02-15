"""Quick test: place a real order through the full SOA system."""
import requests
import json

print("=" * 60)
print("  Placing a test order through the full SOA workflow")
print("=" * 60)

response = requests.post(
    "http://localhost:5001/orders",
    json={
        "customer_name": "Jane Doe",
        "customer_email": "jane@example.com",
        "items": [
            {"product_id": "GADG-101", "product_name": "Wireless Earbuds Pro", "quantity": 2},
            {"product_id": "GADG-205", "product_name": "Smart Watch Ultra", "quantity": 1},
        ],
    },
    timeout=30,
)

print(f"\nStatus: {response.status_code}")
data = response.json()
print(json.dumps(data, indent=2))

print("\n" + "=" * 60)
if response.status_code == 201:
    print(f"  ORDER CONFIRMED!")
    print(f"  Order ID:     {data['order_id']}")
    print(f"  Distributor:  {data['selected_distributor']}")
    print(f"  Total:        £{data['total_amount']:.2f}")
    print(f"  Delivery:     {data['estimated_delivery_days']} days")
    if "comparison" in data:
        print(f"\n  Comparison Scores:")
        for q in data["comparison"]["all_quotations"]:
            marker = " 🏆" if q["distributor"] == data["selected_distributor"] else ""
            print(f"    {q['distributor']}: {q['total_score']}/100 (£{q['total_price']:.2f}){marker}")
else:
    print(f"  FAILED: {data.get('error', 'unknown')}")
print("=" * 60)
