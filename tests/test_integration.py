"""
Integration Test Script for The Gadget Hub.
Tests the full order flow by calling the Order Service API.
Requires all services to be running (use start_all.py first).
Run: pytest tests/test_integration.py -v
"""

import requests
import pytest

ORDER_SERVICE_URL = "http://localhost:5001"
QUOTATION_SERVICE_URL = "http://localhost:5002"


class TestOrderServiceIntegration:
    """Integration tests that require running services."""

    @pytest.fixture(autouse=True)
    def check_services_running(self):
        """Skip tests if services aren't running."""
        try:
            requests.get(f"{ORDER_SERVICE_URL}/health", timeout=2)
        except requests.exceptions.ConnectionError:
            pytest.skip("Services not running. Start with: python start_all.py")

    def test_health_endpoint(self):
        """Order Service health check should return 200."""
        response = requests.get(f"{ORDER_SERVICE_URL}/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_place_order_success(self):
        """Full order placement should return 201 with order details."""
        response = requests.post(
            f"{ORDER_SERVICE_URL}/orders",
            json={
                "customer_name": "Test User",
                "customer_email": "test@example.com",
                "items": [
                    {"product_id": "GADG-101", "product_name": "Wireless Earbuds Pro", "quantity": 1},
                ],
            },
            timeout=30,
        )

        assert response.status_code == 201
        data = response.json()
        assert "order_id" in data
        assert data["status"] == "Confirmed"
        assert data["selected_distributor"] in ["TechWorld", "ElectroCom", "Gadget Central"]
        assert data["total_amount"] > 0
        assert "comparison" in data

    def test_place_order_missing_fields(self):
        """Order without required fields should return 400."""
        response = requests.post(
            f"{ORDER_SERVICE_URL}/orders",
            json={"customer_name": "", "items": []},
        )
        assert response.status_code == 400

    def test_get_order_by_id(self):
        """Should be able to retrieve a placed order by ID."""
        # First, place an order
        place_response = requests.post(
            f"{ORDER_SERVICE_URL}/orders",
            json={
                "customer_name": "Retrieve Test",
                "customer_email": "retrieve@test.com",
                "items": [
                    {"product_id": "GADG-103", "product_name": "USB-C Hub", "quantity": 1},
                ],
            },
            timeout=30,
        )
        order_id = place_response.json()["order_id"]

        # Then, retrieve it
        get_response = requests.get(f"{ORDER_SERVICE_URL}/orders/{order_id}")
        assert get_response.status_code == 200
        assert get_response.json()["order"]["id"] == order_id

    def test_list_orders(self):
        """Should be able to list all orders."""
        response = requests.get(f"{ORDER_SERVICE_URL}/orders")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestQuotationServiceIntegration:
    """Integration tests for the Quotation Service."""

    @pytest.fixture(autouse=True)
    def check_services_running(self):
        try:
            requests.get(f"{QUOTATION_SERVICE_URL}/health", timeout=2)
        except requests.exceptions.ConnectionError:
            pytest.skip("Services not running.")

    def test_get_quotations_from_all_distributors(self):
        """Quotation service should return quotes from all 3 distributors."""
        response = requests.post(
            f"{QUOTATION_SERVICE_URL}/quotations",
            json={
                "products": [
                    {"product_id": "GADG-101", "quantity": 1},
                ],
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total_distributors"] == 3
        assert data["valid_count"] >= 1
