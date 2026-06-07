"""Tests for Billing entity"""
import pytest
from sqlmodel import Session

from app.entities import Billing, BillingReq, BillingRes


def test_billing_creation(session: Session):
    """Test creating a billing entity"""
    billing = Billing(
        billing_id="BILLING-001",
        billing_tier="tier1",
        amount=100.0,
        client_id="CLIENT-001",
        client_name="Test Client",
        creater_id="user-001",
        creater_name="Test User",
        updater_id="user-001",
        updater_name="Test User"
    )

    session.add(billing)
    session.commit()
    session.refresh(billing)

    assert billing.billing_id == "BILLING-001"
    assert billing.billing_tier == "tier1"
    assert billing.amount == 100.0
    assert billing.client_id == "CLIENT-001"
    assert billing.client_name == "Test Client"
    assert billing.creater_id == "user-001"
    assert billing.updater_id == "user-001"


def test_billing_without_client(session: Session):
    """Test creating a billing without client"""
    billing = Billing(
        billing_id="BILLING-002",
        billing_tier="tier2",
        amount=50.0,
        creater_id="user-001",
        creater_name="Test User",
        updater_id="user-001",
        updater_name="Test User"
    )

    session.add(billing)
    session.commit()
    session.refresh(billing)

    assert billing.billing_id == "BILLING-002"
    assert billing.client_id is None
    assert billing.client_name is None


def test_billing_req_model():
    """Test BillingReq request model"""
    billing_req = BillingReq(
        billing_tier="tier1",
        amount=100.0,
        client_id="CLIENT-001"
    )

    assert billing_req.billing_tier == "tier1"
    assert billing_req.amount == 100.0
    assert billing_req.client_id == "CLIENT-001"


def test_billing_res_model():
    """Test BillingRes response model"""
    billing_res = BillingRes(
        billing_id="BILLING-004",
        billing_tier="tier2",
        amount=200.0,
        creater_id="user-001",
        creater_name="Test User",
        updater_id="user-001",
        updater_name="Test User"
    )

    assert billing_res.billing_id == "BILLING-004"
    assert billing_res.billing_tier == "tier2"
    assert billing_res.amount == 200.0
