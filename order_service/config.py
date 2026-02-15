"""
Configuration for the Order Service.
Contains URLs for all other services and database path.
"""

import os

# ──────────────────────────────────────────
# Service URLs
# ──────────────────────────────────────────
QUOTATION_SERVICE_URL = os.environ.get("QUOTATION_URL", "http://localhost:5002")
NOTIFICATION_SERVICE_URL = os.environ.get("NOTIFICATION_URL", "http://localhost:5006")

DISTRIBUTOR_URLS = {
    "TechWorld": os.environ.get("TECHWORLD_URL", "http://localhost:5003"),
    "ElectroCom": os.environ.get("ELECTROCOM_URL", "http://localhost:5004"),
    "Gadget Central": os.environ.get("GADGETCENTRAL_URL", "http://localhost:5005"),
}

# ──────────────────────────────────────────
# Database
# ──────────────────────────────────────────
DB_PATH = os.environ.get(
    "DB_PATH",
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "gadgethub.db"),
)
