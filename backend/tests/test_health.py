"""
Test suite for REVIVE AI API endpoints.
"""

import pytest
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient

from app.models.customer import Customer
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase


class TestHealth:
    """Tests for health check endpoint."""
    
    def test_health_check_success(self, client: TestClient):
        """Test health check endpoint returns healthy status."""
        response = client.get("/api/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "revive-ai"
        assert data["database"] in ["connected", "disconnected"]


class TestCustomers:
    """Tests for customer endpoints."""
    
    @pytest.fixture(autouse=True)
    def setup_customers(self, db: Session):
        """Setup test customers."""
        # Create test customers
        customers = [
            Customer(
                customer_id=f"CUST_00000{i}",
                name=f"Test Customer {i}",
                email=f"customer{i}@test.com",
                phone=f"555000000{i}",
                customer_type="INDIVIDUAL",
                lifetime_value=float(i * 1000),
                previous_success_rate=0.85,
                total_payments=10,
                successful_payments=8,
                opted_out=False,
            )
            for i in range(1, 6)
        ]
        
        for customer in customers:
            db.add(customer)
        db.commit()
    
    def test_list_customers(self, client: TestClient):
        """Test listing customers."""
        response = client.get("/api/customers")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "items" in data
        assert "page" in data
        assert "page_size" in data
        assert "total" in data
        assert "pages" in data
        
        assert data["page"] == 1
        assert data["page_size"] == 20
        assert data["total"] == 5
    
    def test_list_customers_pagination(self, client: TestClient):
        """Test customer pagination."""
        response = client.get("/api/customers?page=1&page_size=2")
        
        assert response.status_code == 200
        data = response.json()
        
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert data["pages"] == 3
    
    def test_list_customers_invalid_page(self, client: TestClient):
        """Test pagination with invalid page."""
        response = client.get("/api/customers?page=0")
        
        assert response.status_code == 400
    
    def test_list_customers_invalid_page_size(self, client: TestClient):
        """Test pagination with invalid page size."""
        response = client.get("/api/customers?page_size=101")
        
        assert response.status_code == 400
    
    def test_get_customer(self, client: TestClient):
        """Test getting a specific customer."""
        response = client.get("/api/customers/CUST_000001")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["customer_id"] == "CUST_000001"
        assert data["name"] == "Test Customer 1"
        assert data["email"] == "customer1@test.com"
    
    def test_get_customer_not_found(self, client: TestClient):
        """Test getting a non-existent customer."""
        response = client.get("/api/customers/CUST_NONEXISTENT")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Customer not found"


class TestPayments:
    """Tests for payment endpoints."""
    
    @pytest.fixture(autouse=True)
    def setup_payments(self, db: Session):
        """Setup test payments and customers."""
        # Create test customer
        customer = Customer(
            customer_id="CUST_TEST001",
            name="Test Customer",
            email="test@example.com",
            phone="5550000001",
            customer_type="INDIVIDUAL",
            lifetime_value=5000.0,
            previous_success_rate=0.85,
            total_payments=10,
            successful_payments=8,
            opted_out=False,
        )
        db.add(customer)
        db.commit()
        
        # Create test payments
        payments_data = [
            {
                "payment_id": "PAY_001",
                "status": "SUCCESS",
                "failure_reason": "NONE",
                "payment_method": "CARD",
            },
            {
                "payment_id": "PAY_002",
                "status": "FAILED",
                "failure_reason": "INSUFFICIENT_FUNDS",
                "payment_method": "UPI",
            },
            {
                "payment_id": "PAY_003",
                "status": "FAILED",
                "failure_reason": "CARD_EXPIRED",
                "payment_method": "CARD",
            },
            {
                "payment_id": "PAY_004",
                "status": "PENDING",
                "failure_reason": "NONE",
                "payment_method": "BANK_TRANSFER",
            },
            {
                "payment_id": "PAY_005",
                "status": "SUCCESS",
                "failure_reason": "NONE",
                "payment_method": "WALLET",
            },
        ]
        
        for i, payment_data in enumerate(payments_data, 1):
            payment = Payment(
                payment_id=payment_data["payment_id"],
                customer_id="CUST_TEST001",
                amount=1000.0 * i,
                currency="INR",
                payment_method=payment_data["payment_method"],
                payment_date=datetime.utcnow(),
                status=payment_data["status"],
                failure_reason=payment_data["failure_reason"],
                retry_count=0,
                days_overdue=0,
            )
            db.add(payment)
        db.commit()
    
    def test_list_payments(self, client: TestClient):
        """Test listing payments."""
        response = client.get("/api/payments")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "items" in data
        assert "page" in data
        assert "page_size" in data
        assert "total" in data
        
        assert data["total"] == 5
    
    def test_list_payments_filter_by_status(self, client: TestClient):
        """Test filtering payments by status."""
        response = client.get("/api/payments?status=SUCCESS")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] == 2
        for payment in data["items"]:
            assert payment["status"] == "SUCCESS"
    
    def test_list_payments_filter_by_failure_reason(self, client: TestClient):
        """Test filtering payments by failure reason."""
        response = client.get("/api/payments?failure_reason=INSUFFICIENT_FUNDS")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] == 1
        assert data["items"][0]["failure_reason"] == "INSUFFICIENT_FUNDS"
    
    def test_list_payments_filter_by_payment_method(self, client: TestClient):
        """Test filtering payments by payment method."""
        response = client.get("/api/payments?payment_method=CARD")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] == 2
        for payment in data["items"]:
            assert payment["payment_method"] == "CARD"
    
    def test_list_payments_pagination(self, client: TestClient):
        """Test payment pagination."""
        response = client.get("/api/payments?page=1&page_size=2")
        
        assert response.status_code == 200
        data = response.json()
        
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["page_size"] == 2
    
    def test_get_payment(self, client: TestClient):
        """Test getting a specific payment."""
        response = client.get("/api/payments/PAY_001")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["payment_id"] == "PAY_001"
        assert data["status"] == "SUCCESS"
        assert data["customer_id"] == "CUST_TEST001"
    
    def test_get_payment_not_found(self, client: TestClient):
        """Test getting a non-existent payment."""
        response = client.get("/api/payments/PAY_NONEXISTENT")
        
        assert response.status_code == 404
        assert response.json()["detail"] == "Payment not found"
    
    def test_list_payments_multiple_filters(self, client: TestClient):
        """Test filtering payments with multiple criteria."""
        response = client.get("/api/payments?status=FAILED&payment_method=CARD")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] == 1
        payment = data["items"][0]
        assert payment["status"] == "FAILED"
        assert payment["payment_method"] == "CARD"


class TestRoot:
    """Tests for root endpoint."""
    
    def test_root_endpoint(self, client: TestClient):
        """Test root endpoint returns info."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "message" in data
        assert "service" in data
        assert "version" in data
        assert data["service"] == "REVIVE AI — Revenue Recovery Agent"
