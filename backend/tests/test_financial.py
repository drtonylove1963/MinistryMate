import pytest
from datetime import datetime, date, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.models.financial import FinancialReport, TaxReceipt, ReportType, ReportStatus, ReportFormat, TaxReceiptStatus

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

class TestFinancialReports:
    """Test financial report endpoints"""

    def test_create_financial_report(self, client, auth_headers):
        """Test creating a financial report"""
        report_data = {
            "report_type": "donation_summary",
            "title": "Test Donation Report",
            "description": "Test report for donations",
            "format": "pdf",
            "start_date": (datetime.now() - timedelta(days=30)).date().isoformat(),
            "end_date": datetime.now().date().isoformat(),
            "config": {"include_charts": True},
            "filters": {"min_amount": 10}
        }

        response = client.post(
            "/api/v1/financial/reports",
            json=report_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Test Donation Report"
        assert data["report_type"] == "donation_summary"
        assert data["status"] == "generating"
        assert "id" in data

    def test_get_financial_report(self, client, auth_headers):
        """Test getting a specific financial report"""
        # First create a report
        report_data = {
            "report_type": "donation_summary",
            "title": "Test Report",
            "format": "pdf",
            "start_date": (datetime.now() - timedelta(days=30)).date().isoformat(),
            "end_date": datetime.now().date().isoformat()
        }

        create_response = client.post(
            "/api/v1/financial/reports",
            json=report_data,
            headers=auth_headers
        )
        report_id = create_response.json()["id"]

        # Now get the report
        response = client.get(
            f"/api/v1/financial/reports/{report_id}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == report_id
        assert data["title"] == "Test Report"

    def test_get_nonexistent_financial_report(self, client, auth_headers):
        """Test getting a nonexistent financial report"""
        response = client.get(
            "/api/v1/financial/reports/999",
            headers=auth_headers
        )

        assert response.status_code == 404

    def test_list_financial_reports(self, client, auth_headers):
        """Test listing financial reports"""
        # Create a few reports
        for i in range(3):
            report_data = {
                "report_type": "donation_summary",
                "title": f"Test Report {i}",
                "format": "pdf",
                "start_date": (datetime.now() - timedelta(days=30)).date().isoformat(),
                "end_date": datetime.now().date().isoformat()
            }

            client.post(
                "/api/v1/financial/reports",
                json=report_data,
                headers=auth_headers
            )

        response = client.get(
            "/api/v1/financial/reports",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["reports"]) >= 3
        assert data["total"] >= 3

    def test_list_financial_reports_with_filters(self, client, auth_headers):
        """Test listing financial reports with filters"""
        # Create reports with different types
        report_types = ["donation_summary", "tax_receipt", "financial_statement"]
        for i, report_type in enumerate(report_types):
            report_data = {
                "report_type": report_type,
                "title": f"Test Report {i}",
                "format": "pdf",
                "start_date": (datetime.now() - timedelta(days=30)).date().isoformat(),
                "end_date": datetime.now().date().isoformat()
            }

            client.post(
                "/api/v1/financial/reports",
                json=report_data,
                headers=auth_headers
            )

        # Filter by report type
        response = client.get(
            "/api/v1/financial/reports?report_type=donation_summary",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(r["report_type"] == "donation_summary" for r in data["reports"])

class TestTaxReceipts:
    """Test tax receipt endpoints"""

    def test_create_tax_receipt(self, client, auth_headers):
        """Test creating a tax receipt"""
        receipt_data = {
            "donor_id": 1,
            "receipt_year": 2024,
            "organization_name": "Test Organization",
            "organization_address": "123 Test St",
            "donor_name": "Test Donor",
            "donor_address": "456 Donor Ave",
            "donor_city": "Test City",
            "donor_state_province": "TS",
            "donor_postal_code": "12345",
            "delivery_method": "email",
            "total_amount": 100.00,
            "tax_deductible_amount": 100.00
        }

        response = client.post(
            "/api/v1/financial/tax/receipts",
            json=receipt_data,
            headers=auth_headers
        )

        assert response.status_code == 201
        data = response.json()
        assert data["donor_name"] == "Test Donor"
        assert data["receipt_year"] == 2024
        assert data["status"] == "draft"
        assert "receipt_number" in data

    def test_get_tax_receipt(self, client, auth_headers):
        """Test getting a specific tax receipt"""
        # First create a receipt
        receipt_data = {
            "donor_id": 1,
            "receipt_year": 2024,
            "organization_name": "Test Organization",
            "donor_name": "Test Donor",
            "total_amount": 100.00,
            "tax_deductible_amount": 100.00
        }

        create_response = client.post(
            "/api/v1/financial/tax/receipts",
            json=receipt_data,
            headers=auth_headers
        )
        receipt_id = create_response.json()["id"]

        # Now get the receipt
        response = client.get(
            f"/api/v1/financial/tax/receipts/{receipt_id}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == receipt_id
        assert data["donor_name"] == "Test Donor"

    def test_get_nonexistent_tax_receipt(self, client, auth_headers):
        """Test getting a nonexistent tax receipt"""
        response = client.get(
            "/api/v1/financial/tax/receipts/999",
            headers=auth_headers
        )

        assert response.status_code == 404

    def test_list_tax_receipts(self, client, auth_headers):
        """Test listing tax receipts"""
        # Create a few receipts
        for i in range(3):
            receipt_data = {
                "donor_id": 1,
                "receipt_year": 2024,
                "organization_name": "Test Organization",
                "donor_name": f"Test Donor {i}",
                "total_amount": 100.00 + i * 50,
                "tax_deductible_amount": 100.00 + i * 50
            }

            client.post(
                "/api/v1/financial/tax/receipts",
                json=receipt_data,
                headers=auth_headers
            )

        response = client.get(
            "/api/v1/financial/tax/receipts",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["receipts"]) >= 3
        assert data["total"] >= 3
        assert data["total_amount"] > 0

    def test_list_tax_receipts_with_filters(self, client, auth_headers):
        """Test listing tax receipts with filters"""
        # Create receipts for different years
        for year in [2023, 2024]:
            receipt_data = {
                "donor_id": 1,
                "receipt_year": year,
                "organization_name": "Test Organization",
                "donor_name": "Test Donor",
                "total_amount": 100.00,
                "tax_deductible_amount": 100.00
            }

            client.post(
                "/api/v1/financial/tax/receipts",
                json=receipt_data,
                headers=auth_headers
            )

        # Filter by year
        response = client.get(
            "/api/v1/financial/tax/receipts?receipt_year=2024",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert all(r["receipt_year"] == 2024 for r in data["receipts"])

class TestFinancialAnalytics:
    """Test financial analytics endpoints"""

    def test_get_financial_analytics(self, client, auth_headers):
        """Test getting financial analytics"""
        response = client.get(
            "/api/v1/financial/analytics",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "donation_analytics" in data
        assert "category_analytics" in data
        assert "campaign_analytics" in data
        assert "gateway_analytics" in data
        assert "generated_at" in data

    def test_get_financial_analytics_with_date_range(self, client, auth_headers):
        """Test getting financial analytics with date range"""
        start_date = (datetime.now() - timedelta(days=30)).date().isoformat()
        end_date = datetime.now().date().isoformat()

        response = client.get(
            f"/api/v1/financial/analytics?date_from={start_date}&date_to={end_date}",
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert "donation_analytics" in data

class TestValidation:
    """Test input validation"""

    def test_create_report_invalid_dates(self, client, auth_headers):
        """Test creating report with invalid date range"""
        report_data = {
            "report_type": "donation_summary",
            "title": "Test Report",
            "format": "pdf",
            "start_date": datetime.now().date().isoformat(),
            "end_date": (datetime.now() - timedelta(days=30)).date().isoformat()  # End before start
        }

        response = client.post(
            "/api/v1/financial/reports",
            json=report_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    def test_create_receipt_invalid_year(self, client, auth_headers):
        """Test creating receipt with invalid year"""
        receipt_data = {
            "donor_id": 1,
            "receipt_year": 1999,  # Invalid year
            "organization_name": "Test Organization",
            "donor_name": "Test Donor",
            "total_amount": 100.00,
            "tax_deductible_amount": 100.00
        }

        response = client.post(
            "/api/v1/financial/tax/receipts",
            json=receipt_data,
            headers=auth_headers
        )

        assert response.status_code == 422

    def test_unauthorized_access(self, client):
        """Test accessing endpoints without authentication"""
        response = client.get("/api/v1/financial/reports")
        assert response.status_code == 401

        response = client.get("/api/v1/financial/analytics")
        assert response.status_code == 401