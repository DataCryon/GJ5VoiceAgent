"""
GJ 5 Fashion — API Route Tests
=================================
Integration tests for all API endpoints.
Uses FastAPI TestClient with httpx.
"""

import pytest
from fastapi.testclient import TestClient

from main import app


# ── Test Client Fixture ───────────────────────────────────────────
@pytest.fixture(scope="module")
def client():
    """Create a reusable test client."""
    with TestClient(app) as c:
        yield c


# ====================================================================
# HEALTH CHECK
# ====================================================================

class TestHealthCheck:
    """Tests for the /health endpoint."""

    def test_health_check_returns_200(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


# ====================================================================
# BRANCHES
# ====================================================================

class TestBranches:
    """Tests for branch-related endpoints."""

    def test_get_all_branches(self, client: TestClient):
        response = client.get("/api/v1/branches")
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert isinstance(body["data"], list)

    def test_get_branch_timing_valid_city(self, client: TestClient):
        response = client.get("/api/v1/branch-timing", params={"city": "Ahmedabad"})
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert "open_time" in body["data"]
        assert "close_time" in body["data"]

    def test_get_branch_timing_invalid_city(self, client: TestClient):
        response = client.get("/api/v1/branch-timing", params={"city": "Mumbai"})
        assert response.status_code == 400


# ====================================================================
# COLLECTIONS
# ====================================================================

class TestCollections:
    """Tests for collection pricing endpoints."""

    def test_get_collection_price_valid(self, client: TestClient):
        response = client.get(
            "/api/v1/collection-price", params={"category": "sherwani"}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert "starting_price" in body["data"]

    def test_get_collection_price_invalid(self, client: TestClient):
        response = client.get(
            "/api/v1/collection-price", params={"category": "jeans"}
        )
        assert response.status_code == 400


# ====================================================================
# INVENTORY
# ====================================================================

class TestInventory:
    """Tests for size availability endpoints."""

    def test_check_size_valid(self, client: TestClient):
        response = client.get(
            "/api/v1/check-size",
            params={"category": "sherwani", "size": "XL"},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["success"] is True
        assert "available" in body["data"]

    def test_check_size_invalid_category(self, client: TestClient):
        response = client.get(
            "/api/v1/check-size",
            params={"category": "jeans", "size": "M"},
        )
        assert response.status_code == 400


# ====================================================================
# LEADS
# ====================================================================

class TestLeads:
    """Tests for lead capture endpoints."""

    def test_save_lead_valid(self, client: TestClient):
        response = client.post(
            "/api/v1/save-lead",
            json={
                "customer_name": "Test User",
                "phone": "+919876543210",
                "budget": "20000-30000",
                "wedding_date": "2026-12-15",
            },
        )
        assert response.status_code == 201
        body = response.json()
        assert body["success"] is True

    def test_save_lead_missing_fields(self, client: TestClient):
        response = client.post("/api/v1/save-lead", json={})
        assert response.status_code == 422


# ====================================================================
# APPOINTMENTS
# ====================================================================

class TestAppointments:
    """Tests for appointment booking endpoints."""

    def test_book_appointment_valid(self, client: TestClient):
        response = client.post(
            "/api/v1/book-appointment",
            json={
                "customer_name": "Test User",
                "phone": "+919876543210",
                "branch_city": "Ahmedabad",
                "appointment_date": "2027-01-15",
                "appointment_time": "3:00 PM",
                "notes": "Looking for sherwani",
            },
        )
        assert response.status_code == 201
        body = response.json()
        assert body["success"] is True

    def test_book_appointment_missing_fields(self, client: TestClient):
        response = client.post("/api/v1/book-appointment", json={})
        assert response.status_code == 422
