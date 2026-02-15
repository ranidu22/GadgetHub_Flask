"""Debug test: see the raw response from Order Service."""
import requests

response = requests.post(
    "http://localhost:5001/orders",
    json={
        "customer_name": "Jane Doe",
        "customer_email": "jane@example.com",
        "items": [
            {"product_id": "GADG-101", "product_name": "Wireless Earbuds Pro", "quantity": 2},
        ],
    },
    timeout=30,
)

print(f"Status: {response.status_code}")
print(f"Headers: {dict(response.headers)}")
print(f"Body: {response.text[:2000]}")
