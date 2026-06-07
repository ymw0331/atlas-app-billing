"""Shared test fixtures and configuration"""
import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.ext.asyncio import create_async_engine
from datetime import datetime

from app.main import app
from app.entities import Billing


@pytest.fixture(name="engine")
async def engine_fixture():
    """Create an in-memory SQLite database engine for testing"""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture(name="session")
def session_fixture():
    """Create an in-memory SQLite database session for sync testing"""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture():
    """Create a FastAPI test client"""
    return TestClient(app)


@pytest.fixture(name="sample_billing")
def sample_billing_fixture():
    """Create a sample billing for testing"""
    return Billing(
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
