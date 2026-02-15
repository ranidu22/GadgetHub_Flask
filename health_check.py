"""Quick health check for all services."""
import requests

services = [
    ("Order Service", "http://localhost:5001"),
    ("Quotation Service", "http://localhost:5002"),
    ("TechWorld", "http://localhost:5003"),
    ("ElectroCom", "http://localhost:5004"),
    ("Gadget Central", "http://localhost:5005"),
    ("Notification", "http://localhost:5006"),
]

print("=" * 50)
print("Service Health Check")
print("=" * 50)
for name, url in services:
    try:
        r = requests.get(f"{url}/health", timeout=3)
        print(f"  {name}: {r.json()['status']}")
    except Exception as e:
        print(f"  {name}: OFFLINE ({e})")
print("=" * 50)
