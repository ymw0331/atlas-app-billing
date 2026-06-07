"""Tests for Billing APIs"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel.ext.asyncio.session import AsyncSession

from app.main import app
from app.entities import Billing
from app.settings.settings import settings


class MockAtlasAsyncdb:
    """Mock AtlasAsyncdb for testing"""
    def __init__(self, engine):
        self.engine = engine

    async def get_engine(self):
        return self.engine

    async def dispose(self):
        pass


@pytest.fixture(name="test_client")
def test_client_fixture(engine):
    """Create a test client with mock atlas_asyncdb and settings"""
    # Set up mock atlas_asyncdb and settings in app state
    app.state.atlas_asyncdb = MockAtlasAsyncdb(engine)
    app.state.atlas_settings = settings
    client = TestClient(app)
    yield client
    # Cleanup
    if hasattr(app.state, 'atlas_asyncdb'):
        delattr(app.state, 'atlas_asyncdb')
    if hasattr(app.state, 'atlas_settings'):
        delattr(app.state, 'atlas_settings')


@pytest.fixture
async def sample_billing_in_db(engine):
    """Create a sample billing in the database"""
    billing = Billing(
        billing_id="BILLING-TEST-001",
        billing_tier="tier1",
        amount=100.0,
        client_id="CLIENT-001",
        client_name="Test Client",
        creater_id="user-001",
        creater_name="Test User",
        updater_id="user-001",
        updater_name="Test User"
    )
    async with AsyncSession(engine) as session:
        session.add(billing)
        await session.commit()
        await session.refresh(billing)
    return billing


async def create_test_billing(engine, billing):
    """Helper to create test billing in the database"""
    async with AsyncSession(engine) as session:
        for billing in billing:
            session.add(billing)
        await session.commit()


def test_create_billing(test_client: TestClient):
    """Test POST /billing/billing/v1/ - Create a new billing"""
    billing_data = {
        "billing_tier": "tier1",
        "amount": 100.0,
        "client_id": "CLIENT-001"
    }

    response = test_client.post("/billing/billing/v1/", json=billing_data)

    assert response.status_code == 201
    data = response.json()
    assert "billing_id" in data  # billing_id is auto-generated
    assert data["billing_tier"] == "tier1"
    assert data["amount"] == 100.0
    assert data["client_id"] == "CLIENT-001"


def test_get_billing(test_client: TestClient, sample_billing_in_db):
    """Test GET /billing/billing/v1/{billing_id} - Get a billing by ID"""
    response = test_client.get(f"/billing/billing/v1/{sample_billing_in_db.billing_id}")

    assert response.status_code == 200
    data = response.json()
    assert data["billing_id"] == sample_billing_in_db.billing_id
    assert data["billing_tier"] == sample_billing_in_db.billing_tier
    assert data["amount"] == sample_billing_in_db.amount


def test_get_billing_not_found(test_client: TestClient):
    """Test getting a non-existent billing"""
    response = test_client.get("/billing/billing/v1/BILLING-999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_all_billing(test_client: TestClient, engine):
    """Test GET /billing/billing/v1/ - Get all billing"""
    # Create multiple billing
    billing = [
        Billing(
            billing_id=f"BILLING-{i}",
            billing_tier="tier1",
            amount=100.0 * i,
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        )
        for i in range(1, 4)
    ]
    await create_test_billing(engine, billing)

    response = test_client.get("/billing/billing/v1/")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3


@pytest.mark.asyncio
async def test_get_all_billing_with_pagination(test_client: TestClient, engine):
    """Test getting billing with pagination"""
    # Create multiple billing
    billing = [
        Billing(
            billing_id=f"BILLING-PAGE-{i}",
            billing_tier="tier1",
            amount=100.0,
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        )
        for i in range(5)
    ]
    await create_test_billing(engine, billing)

    response = test_client.get("/billing/billing/v1/?skip=1&limit=2")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_get_all_billing_filtered_by_tier(test_client: TestClient, engine):
    """Test getting billing filtered by tier"""
    billing = [
        Billing(
            billing_id="BILLING-T1",
            billing_tier="tier1",
            amount=100.0,
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
        Billing(
            billing_id="BILLING-T2",
            billing_tier="tier2",
            amount=50.0,
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
    ]
    await create_test_billing(engine, billing)

    response = test_client.get("/billing/billing/v1/?billing_tier=tier1")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["billing_tier"] == "tier1"


def test_update_billing(test_client: TestClient, sample_billing_in_db):
    """Test PUT /billing/billing/v1/{billing_id} - Update a billing"""
    update_data = {
        "amount": 200.0,
        "client_id": "CLIENT-999"
    }

    response = test_client.put(
        f"/billing/billing/v1/{sample_billing_in_db.billing_id}",
        json=update_data
    )

    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 200.0
    assert data["client_id"] == "CLIENT-999"


def test_update_billing_not_found(test_client: TestClient):
    """Test updating a non-existent billing"""
    response = test_client.put("/billing/billing/v1/BILLING-999", json={"amount": 200.0})

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


def test_update_billing_no_fields(test_client: TestClient, sample_billing_in_db):
    """Test updating a billing with no fields"""
    response = test_client.put(f"/billing/billing/v1/{sample_billing_in_db.billing_id}", json={})

    assert response.status_code == 400
    assert "No fields to update" in response.json()["detail"]


def test_delete_billing(test_client: TestClient, sample_billing_in_db):
    """Test DELETE /billing/billing/v1/{billing_id} - Delete a billing"""
    response = test_client.delete(f"/billing/billing/v1/{sample_billing_in_db.billing_id}")

    assert response.status_code == 204

    # Verify it's deleted
    get_response = test_client.get(f"/billing/billing/v1/{sample_billing_in_db.billing_id}")
    assert get_response.status_code == 404


def test_delete_billing_not_found(test_client: TestClient):
    """Test deleting a non-existent billing"""
    response = test_client.delete("/billing/billing/v1/BILLING-999")

    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_billing_by_client(test_client: TestClient, engine):
    """Test GET /billing/billing/v1/client/{client_id} - Get billing by client"""
    billing = [
        Billing(
            billing_id="BILLING-C1-1",
            billing_tier="tier1",
            amount=100.0,
            client_id="CLIENT-001",
            client_name="Client 1",
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
        Billing(
            billing_id="BILLING-C1-2",
            billing_tier="tier1",
            amount=150.0,
            client_id="CLIENT-001",
            client_name="Client 1",
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
    ]
    await create_test_billing(engine, billing)

    response = test_client.get("/billing/billing/v1/client/CLIENT-001")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(billing["client_id"] == "CLIENT-001" for billing in data)


@pytest.mark.asyncio
async def test_get_unassigned_billing(test_client: TestClient, engine):
    """Test GET /billing/billing/v1/unassigned/list - Get unassigned billing"""
    billing = [
        Billing(
            billing_id="BILLING-UNASSIGNED",
            billing_tier="tier1",
            amount=100.0,
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
        Billing(
            billing_id="BILLING-ASSIGNED",
            billing_tier="tier1",
            amount=150.0,
            client_id="CLIENT-001",
            client_name="Client 1",
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
    ]
    await create_test_billing(engine, billing)

    response = test_client.get("/billing/billing/v1/unassigned/list")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["billing_id"] == "BILLING-UNASSIGNED"
    assert data[0]["client_id"] is None
