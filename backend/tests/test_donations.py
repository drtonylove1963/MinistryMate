import pytest
from datetime import datetime, date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.models.donation import Donation, DonationCategory, DonationCampaign, DonationStatus, DonationType

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def client():
    Base.metadata.create_all(bind=engine)
    yield TestClient(app)
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def test_user(client):
    user_data = {
        "email": "test@example.com",
        "password": "testpassword",
        "first_name": "Test",
        "last_name": "User"
    }
    response = client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 200
    return response.json()

@pytest.fixture
def auth_headers(client, test_user):
    login_data = {
        "username": "test@example.com",
        "password": "testpassword"
    }
    response = client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def test_category(client, auth_headers):
    category_data = {
        "name": "General",
        "description": "General donations",
        "is_tax_deductible": True
    }
    response = client.post("/api/v1/donations/categories", json=category_data, headers=auth_headers)
    assert response.status_code == 201
    return response.json()

@pytest.fixture
def test_campaign(client, auth_headers):
    campaign_data = {
        "name": "Building Fund",
        "description": "Fund for new building",
        "goal_amount": 10000.00,
        "is_active": True
    }
    response = client.post("/api/v1/donations/campaigns", json=campaign_data, headers=auth_headers)
    assert response.status_code == 201
    return response.json()

class TestDonations:
    """Test donation endpoints"""

    def test_create_donation(self, client, auth_headers, test_category, test_campaign):
        """Test creating a donation"""
        donation_data = {
            "donor_id": 1,
            "amount": 100.00,
            "currency": "USD",
            "donation_type": "one_time",
            "category_id": test_category["id"],
            "campaign_id": test_campaign["id"],
            "is_anonymous": False,
            "is_tax_deductible": True
        }

        response = client.post(
            "/api/v1/donations/",
            json=donation_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["amount"] == 100.00
        assert data["currency"] == "USD"
        assert data["donation_type"] == "one_time"
        assert data["status"] == "pending"
        assert "id" in data

    def test_create_donation_invalid_amount(self, client, auth_headers):
        """Test creating donation with invalid amount"""
        donation_data = {
            "donor_id": 1,
            "amount": -100.00,  # Invalid negative amount
            "currency": "USD",
            "donation_type": "one_time"
        }

        response = client.post(
            "/api/v1/donations/",
            json=donation_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    def test_get_donation(self, client, auth_headers, test_category, test_campaign):
        """Test getting a specific donation"""
        # First create a donation
        donation_data = {
            "donor_id": 1,
            "amount": 100.00,
            "currency": "USD",
            "donation_type": "one_time",
            "category_id": test_category["id"],
            "campaign_id": test_campaign["id"]
        }

        create_response = client.post(
            "/api/v1/donations/",
            json=donation_data,
            headers=auth_headers
        )
        donation_id = create_response.json()["id"]

        # Now get the donation
        response = client.get(
            f"/api/v1/donations/{donation_id}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == donation_id
        assert data["amount"] == 100.00

    def test_get_nonexistent_donation(self, client, auth_headers):
        """Test getting a nonexistent donation"""
        response = client.get(
            "/api/v1/donations/999",
            headers=auth_headers
        )

        assert response.status_code == 404

    def test_update_donation(self, client, auth_headers, test_category, test_campaign):
        """Test updating a donation"""
        # First create a donation
        donation_data = {
            "donor_id": 1,
            "amount": 100.00,
            "currency": "USD",
            "donation_type": "one_time",
            "category_id": test_category["id"],
            "campaign_id": test_campaign["id"]
        }

        create_response = client.post(
            "/api/v1/donations/",
            json=donation_data,
            headers=auth_headers
        )
        donation_id = create_response.json()["id"]

        # Update the donation
        update_data = {
            "status": "completed",
            "notes": "Test donation completed"
        }

        response = client.put(
            f"/api/v1/donations/{donation_id}",
            json=update_data,
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "completed"
        assert data["notes"] == "Test donation completed"

    def test_list_donations(self, client, auth_headers, test_category, test_campaign):
        """Test listing donations"""
        # Create a few donations
        for i in range(3):
            donation_data = {
                "donor_id": 1,
                "amount": 100.00 + i * 50,
                "currency": "USD",
                "donation_type": "one_time",
                "category_id": test_category["id"],
                "campaign_id": test_campaign["id"]
            }

            client.post(
                "/api/v1/donations/",
                json=donation_data,
                headers=auth_headers
            )

        response = client.get(
            "/api/v1/donations/",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["donations"]) >= 3
        assert data["total"] >= 3

    def test_list_donations_with_filters(self, client, auth_headers, test_category, test_campaign):
        """Test listing donations with filters"""
        # Create donations with different statuses
        statuses = ["pending", "completed", "failed"]
        for i, status in enumerate(statuses):
            donation_data = {
                "donor_id": 1,
                "amount": 100.00,
                "currency": "USD",
                "donation_type": "one_time",
                "status": status,
                "category_id": test_category["id"],
                "campaign_id": test_campaign["id"]
            }

            client.post(
                "/api/v1/donations/",
                json=donation_data,
                headers=auth_headers
            )

        # Filter by status
        response = client.get(
            "/api/v1/donations?status=completed",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(d["status"] == "completed" for d in data["donations"])

    def test_list_donations_with_amount_range(self, client, auth_headers, test_category, test_campaign):
        """Test listing donations with amount range filter"""
        # Create donations with different amounts
        amounts = [50.00, 100.00, 200.00, 500.00]
        for amount in amounts:
            donation_data = {
                "donor_id": 1,
                "amount": amount,
                "currency": "USD",
                "donation_type": "one_time",
                "category_id": test_category["id"],
                "campaign_id": test_campaign["id"]
            }

            client.post(
                "/api/v1/donations/",
                json=donation_data,
                headers=auth_headers
            )

        # Filter by amount range
        response = client.get(
            "/api/v1/donations?min_amount=75&max_amount=250",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(75 <= d["amount"] <= 250 for d in data["donations"])

class TestRecurringDonations:
    """Test recurring donation endpoints"""

    def test_create_recurring_donation(self, client, auth_headers):
        """Test creating a recurring donation"""
        # First need to create a payment method (mock for now)
        recurring_data = {
            "donor_id": 1,
            "amount": 50.00,
            "currency": "USD",
            "frequency": "monthly",
            "start_date": date.today().isoformat(),
            "payment_method_id": 1  # Mock payment method
        }

        response = client.post(
            "/api/v1/donations/recurring",
            json=recurring_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["amount"] == 50.00
        assert data["frequency"] == "monthly"
        assert data["status"] == "pending"

    def test_create_recurring_donation_invalid_frequency(self, client, auth_headers):
        """Test creating recurring donation with invalid frequency"""
        recurring_data = {
            "donor_id": 1,
            "amount": 50.00,
            "currency": "USD",
            "frequency": "invalid_frequency",  # Invalid frequency
            "start_date": date.today().isoformat(),
            "payment_method_id": 1
        }

        response = client.post(
            "/api/v1/donations/recurring",
            json=recurring_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    def test_list_recurring_donations(self, client, auth_headers):
        """Test listing recurring donations"""
        response = client.get(
            "/api/v1/donations/recurring",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

class TestDonationCategories:
    """Test donation category endpoints"""

    def test_create_category(self, client, auth_headers):
        """Test creating a donation category"""
        category_data = {
            "name": "Missions",
            "description": "Mission work donations",
            "is_tax_deductible": True
        }

        response = client.post(
            "/api/v1/donations/categories",
            json=category_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Missions"
        assert data["is_tax_deductible"] is True

    def test_list_categories(self, client, auth_headers):
        """Test listing donation categories"""
        # Create a few categories
        categories = [
            {"name": "General", "description": "General donations"},
            {"name": "Missions", "description": "Mission work"},
            {"name": "Youth", "description": "Youth programs"}
        ]

        for category in categories:
            client.post(
                "/api/v1/donations/categories",
                json=category,
                headers=auth_headers
            )

        response = client.get(
            "/api/v1/donations/categories",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3
        assert all(c["is_active"] is True for c in data)

class TestDonationCampaigns:
    """Test donation campaign endpoints"""

    def test_create_campaign(self, client, auth_headers):
        """Test creating a donation campaign"""
        campaign_data = {
            "name": "New Building Fund",
            "description": "Fundraising for new church building",
            "goal_amount": 50000.00,
            "start_date": date.today().isoformat(),
            "end_date": (date.today() + timedelta(days=90)).isoformat(),
            "is_active": True
        }

        response = client.post(
            "/api/v1/donations/campaigns",
            json=campaign_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Building Fund"
        assert data["goal_amount"] == 50000.00
        assert data["is_active"] is True

    def test_create_campaign_invalid_dates(self, client, auth_headers):
        """Test creating campaign with invalid date range"""
        campaign_data = {
            "name": "Invalid Campaign",
            "goal_amount": 1000.00,
            "start_date": date.today().isoformat(),
            "end_date": (date.today() - timedelta(days=30)).isoformat()  # End before start
        }

        response = client.post(
            "/api/v1/donations/campaigns",
            json=campaign_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    def test_list_campaigns(self, client, auth_headers):
        """Test listing donation campaigns"""
        # Create a few campaigns
        campaigns = [
            {"name": "General Fund", "goal_amount": 10000.00},
            {"name": "Missions", "goal_amount": 5000.00, "featured": True},
            {"name": "Youth Program", "goal_amount": 7500.00}
        ]

        for campaign in campaigns:
            client.post(
                "/api/v1/donations/campaigns",
                json=campaign,
                headers=auth_headers
            )

        response = client.get(
            "/api/v1/donations/campaigns",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 3

    def test_list_featured_campaigns(self, client, auth_headers):
        """Test listing featured campaigns"""
        # Create regular and featured campaigns
        campaigns = [
            {"name": "Regular Campaign", "goal_amount": 1000.00, "featured": False},
            {"name": "Featured Campaign", "goal_amount": 2000.00, "featured": True}
        ]

        for campaign in campaigns:
            client.post(
                "/api/v1/donations/campaigns",
                json=campaign,
                headers=auth_headers
            )

        response = client.get(
            "/api/v1/donations/campaigns?featured_only=true",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(c["featured"] is True for c in data)

class TestDonationAnalytics:
    """Test donation analytics endpoints"""

    def test_get_donation_analytics(self, client, auth_headers):
        """Test getting donation analytics"""
        response = client.get(
            "/api/v1/donations/analytics/summary",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "total_donations" in data
        assert "total_amount" in data
        assert "unique_donors" in data
        assert "currency" in data

    def test_get_category_analytics(self, client, auth_headers):
        """Test getting category analytics"""
        response = client.get(
            "/api/v1/donations/analytics/categories",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_get_campaign_analytics(self, client, auth_headers):
        """Test getting campaign analytics"""
        response = client.get(
            "/api/v1/donations/analytics/campaigns",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

class TestValidation:
    """Test input validation"""

    def test_unauthorized_access(self, client):
        """Test accessing endpoints without authentication"""
        response = client.get("/api/v1/donations/")
        assert response.status_code == 401

        response = client.get("/api/v1/donations/categories")
        assert response.status_code == 401

    def test_invalid_donation_type(self, client, auth_headers):
        """Test creating donation with invalid type"""
        donation_data = {
            "donor_id": 1,
            "amount": 100.00,
            "currency": "USD",
            "donation_type": "invalid_type"  # Invalid type
        }

        response = client.post(
            "/api/v1/donations/",
            json=donation_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    def test_invalid_status_filter(self, client, auth_headers):
        """Test filtering donations with invalid status"""
        response = client.get(
            "/api/v1/donations?status=invalid_status",
            headers=auth_headers
        )

        assert response.status_code == 400