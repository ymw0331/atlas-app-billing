"""Tests for BillingRepository"""
import pytest
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.entities import Billing
from app.repositories import BillingRepository


@pytest.fixture
def billing_repository(engine: AsyncEngine):
    """Create a BillingRepository instance"""
    return BillingRepository(engine)


@pytest.fixture
async def sample_billing(engine: AsyncEngine):
    """Create sample billing for testing"""
    billing = [
        Billing(
            billing_id="BILLING-001",
            billing_tier="tier1",
            amount=100.0,
            client_id="CLIENT-001",
            client_name="Test Client 1",
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
        Billing(
            billing_id="BILLING-002",
            billing_tier="tier2",
            amount=50.0,
            client_id="CLIENT-002",
            client_name="Test Client 2",
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
        Billing(
            billing_id="BILLING-003",
            billing_tier="tier1",
            amount=150.0,
            creater_id="user-001",
            creater_name="Test User",
            updater_id="user-001",
            updater_name="Test User"
        ),
    ]
    async with AsyncSession(engine) as session:
        for billing in billing:
            session.add(billing)
        await session.commit()
    return billing


@pytest.mark.asyncio
async def test_create_billing(billing_repository: BillingRepository):
    """Test creating a billing"""
    billing = Billing(
        billing_id="BILLING-NEW",
        billing_tier="tier1",
        amount=200.0,
        creater_id="user-001",
        creater_name="Test User",
        updater_id="user-001",
        updater_name="Test User"
    )

    created_billing = await billing_repository.create(billing)

    assert created_billing.billing_id == "BILLING-NEW"
    assert created_billing.billing_tier == "tier1"
    assert created_billing.amount == 200.0


@pytest.mark.asyncio
async def test_get_billing_by_id(billing_repository: BillingRepository, sample_billing):
    """Test getting a billing by ID"""
    billing = await billing_repository.get_by_id("BILLING-001")

    assert billing is not None
    assert billing.billing_id == "BILLING-001"
    assert billing.billing_tier == "tier1"


@pytest.mark.asyncio
async def test_get_billing_by_id_not_found(billing_repository: BillingRepository):
    """Test getting a non-existent billing"""
    billing = await billing_repository.get_by_id("BILLING-999")
    assert billing is None


@pytest.mark.asyncio
async def test_get_all_billing(billing_repository: BillingRepository, sample_billing):
    """Test getting all billing"""
    billing = await billing_repository.get_all()

    assert len(billing) == 3
    assert billing[0].billing_id == "BILLING-001"


@pytest.mark.asyncio
async def test_get_all_billing_with_pagination(billing_repository: BillingRepository, sample_billing):
    """Test getting billing with pagination"""
    billing = await billing_repository.get_all(skip=1, limit=1)

    assert len(billing) == 1
    assert billing[0].billing_id == "BILLING-002"


@pytest.mark.asyncio
async def test_get_all_billing_filtered_by_tier(billing_repository: BillingRepository, sample_billing):
    """Test getting billing filtered by tier"""
    billing = await billing_repository.get_all(billing_tier="tier1")

    assert len(billing) == 2
    assert all(billing.billing_tier == "tier1" for billing in billing)


@pytest.mark.asyncio
async def test_get_all_billing_filtered_by_client(billing_repository: BillingRepository, sample_billing):
    """Test getting billing filtered by client"""
    billing = await billing_repository.get_all(client_id="CLIENT-001")

    assert len(billing) == 1
    assert billing[0].client_id == "CLIENT-001"


@pytest.mark.asyncio
async def test_update_billing(billing_repository: BillingRepository, sample_billing):
    """Test updating a billing"""
    update_data = {
        "amount": 300.0,
        "client_id": "CLIENT-003",
        "client_name": "Updated Client"
    }

    updated_billing = await billing_repository.update("BILLING-001", update_data)

    assert updated_billing is not None
    assert updated_billing.amount == 300.0
    assert updated_billing.client_id == "CLIENT-003"
    assert updated_billing.client_name == "Updated Client"


@pytest.mark.asyncio
async def test_update_billing_not_found(billing_repository: BillingRepository):
    """Test updating a non-existent billing"""
    updated_billing = await billing_repository.update("BILLING-999", {"amount": 100.0})
    assert updated_billing is None


@pytest.mark.asyncio
async def test_delete_billing(billing_repository: BillingRepository, sample_billing):
    """Test deleting a billing"""
    result = await billing_repository.delete("BILLING-001")

    assert result is True
    assert await billing_repository.get_by_id("BILLING-001") is None


@pytest.mark.asyncio
async def test_delete_billing_not_found(billing_repository: BillingRepository):
    """Test deleting a non-existent billing"""
    result = await billing_repository.delete("BILLING-999")
    assert result is False


@pytest.mark.asyncio
async def test_get_billing_by_client(billing_repository: BillingRepository, sample_billing):
    """Test getting billing by client"""
    billing = await billing_repository.get_by_client("CLIENT-001")

    assert len(billing) == 1
    assert billing[0].client_id == "CLIENT-001"


@pytest.mark.asyncio
async def test_get_unassigned_billing(billing_repository: BillingRepository, sample_billing):
    """Test getting unassigned billing"""
    billing = await billing_repository.get_unassigned()

    assert len(billing) == 1
    assert billing[0].billing_id == "BILLING-003"
    assert billing[0].client_id is None


@pytest.mark.asyncio
async def test_get_billing_by_tier(billing_repository: BillingRepository, sample_billing):
    """Test getting billing by tier"""
    billing = await billing_repository.get_by_tier("tier1")

    assert len(billing) == 2
    assert all(billing.billing_tier == "tier1" for billing in billing)
