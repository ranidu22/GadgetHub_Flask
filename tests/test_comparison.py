"""
Unit Tests for the Comparison Algorithm.
Tests the weighted scoring logic in order_service/services.py.
Run: pytest tests/test_comparison.py -v
"""

import sys
import os

# Add parent directory to path so we can import order_service
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from order_service.services import compare_quotations


class TestComparisonAlgorithm:
    """Tests for the weighted comparison algorithm."""

    def test_cheapest_distributor_wins_when_equal_delivery(self):
        """When delivery and availability are equal, cheapest should win."""
        quotations = [
            {"distributor": "TechWorld", "total_price": 100, "estimated_delivery_days": 3, "available_items": 5, "total_items": 5},
            {"distributor": "ElectroCom", "total_price": 200, "estimated_delivery_days": 3, "available_items": 5, "total_items": 5},
            {"distributor": "Gadget Central", "total_price": 150, "estimated_delivery_days": 3, "available_items": 5, "total_items": 5},
        ]

        result = compare_quotations(quotations)

        assert result["best_distributor"] == "TechWorld"
        assert len(result["all_quotations"]) == 3

    def test_fastest_delivery_can_win(self):
        """When price is equal, fastest delivery should win."""
        quotations = [
            {"distributor": "TechWorld", "total_price": 100, "estimated_delivery_days": 10, "available_items": 5, "total_items": 5},
            {"distributor": "ElectroCom", "total_price": 100, "estimated_delivery_days": 1, "available_items": 5, "total_items": 5},
        ]

        result = compare_quotations(quotations)

        # Same price → delivery breaks the tie → ElectroCom wins
        assert result["best_distributor"] == "ElectroCom"

    def test_returns_all_scores_sorted(self):
        """All quotations should be returned sorted by score descending."""
        quotations = [
            {"distributor": "A", "total_price": 300, "estimated_delivery_days": 7, "available_items": 1, "total_items": 5},
            {"distributor": "B", "total_price": 100, "estimated_delivery_days": 1, "available_items": 5, "total_items": 5},
            {"distributor": "C", "total_price": 200, "estimated_delivery_days": 4, "available_items": 3, "total_items": 5},
        ]

        result = compare_quotations(quotations)
        scores = [q["total_score"] for q in result["all_quotations"]]

        assert scores == sorted(scores, reverse=True)

    def test_empty_quotations_returns_error(self):
        """Empty list should return an error, not crash."""
        result = compare_quotations([])
        assert "error" in result

    def test_single_quotation_gets_perfect_score(self):
        """When only one distributor responds, it should get 100/100."""
        quotations = [
            {"distributor": "TechWorld", "total_price": 150, "estimated_delivery_days": 3, "available_items": 5, "total_items": 5},
        ]

        result = compare_quotations(quotations)

        assert result["best_distributor"] == "TechWorld"
        assert result["best_quotation"]["total_score"] == 100

    def test_selection_reason_is_populated(self):
        """Every comparison should include a human-readable selection reason."""
        quotations = [
            {"distributor": "TechWorld", "total_price": 100, "estimated_delivery_days": 3, "available_items": 5, "total_items": 5},
            {"distributor": "ElectroCom", "total_price": 120, "estimated_delivery_days": 1, "available_items": 5, "total_items": 5},
        ]

        result = compare_quotations(quotations)

        assert "selection_reason" in result
        assert len(result["selection_reason"]) > 10

    def test_scores_are_between_zero_and_hundred(self):
        """All scores should be in the range [0, 100]."""
        quotations = [
            {"distributor": "A", "total_price": 50, "estimated_delivery_days": 1, "available_items": 10, "total_items": 10},
            {"distributor": "B", "total_price": 500, "estimated_delivery_days": 14, "available_items": 1, "total_items": 10},
        ]

        result = compare_quotations(quotations)

        for q in result["all_quotations"]:
            assert 0 <= q["total_score"] <= 100, f"Score out of range: {q['total_score']}"

    def test_error_quotations_are_excluded(self):
        """Quotations with errors should be filtered out."""
        quotations = [
            {"distributor": "TechWorld", "total_price": 100, "estimated_delivery_days": 3, "available_items": 5, "total_items": 5},
            {"distributor": "ElectroCom", "error": "Connection refused", "total_price": 0, "available_items": 0, "estimated_delivery_days": 999},
        ]

        result = compare_quotations(quotations)

        assert result["best_distributor"] == "TechWorld"
        assert len(result["all_quotations"]) == 1  # Only valid one
