from typing import Optional
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncEngine
from app.entities import Billing


class BillingRepository:
    """Repository class for Billing entity CRUD operations"""

    def __init__(self, engine: AsyncEngine):
        self.engine = engine

    async def create(self, billing: Billing) -> Billing:
        """Create a new billing"""
        async with AsyncSession(self.engine) as session:
            session.add(billing)
            await session.commit()
            await session.refresh(billing)
            return billing

    async def get_by_id(self, billing_id: str) -> Optional[Billing]:
        """Get a billing by ID"""
        async with AsyncSession(self.engine) as session:
            statement = select(Billing).where(Billing.billing_id == billing_id)
            result = await session.exec(statement)
            return result.first()

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        billing_tier: Optional[str] = None,
        client_id: Optional[str] = None
    ) -> list[Billing]:
        """Get all billing with optional filtering"""
        async with AsyncSession(self.engine) as session:
            statement = select(Billing)

            if billing_tier:
                statement = statement.where(Billing.billing_tier == billing_tier)
            if client_id:
                statement = statement.where(Billing.client_id == client_id)

            statement = statement.offset(skip).limit(limit)
            result = await session.exec(statement)
            return list(result.all())

    async def update(self, billing_id: str, billing_data: dict) -> Optional[Billing]:
        """Update a billing"""
        async with AsyncSession(self.engine) as session:
            statement = select(Billing).where(Billing.billing_id == billing_id)
            result = await session.exec(statement)
            billing = result.first()

            if not billing:
                return None

            for key, value in billing_data.items():
                if hasattr(billing, key):
                    setattr(billing, key, value)

            session.add(billing)
            await session.commit()
            await session.refresh(billing)
            return billing

    async def delete(self, billing_id: str) -> bool:
        """Delete a billing"""
        async with AsyncSession(self.engine) as session:
            statement = select(Billing).where(Billing.billing_id == billing_id)
            result = await session.exec(statement)
            billing = result.first()

            if not billing:
                return False

            await session.delete(billing)
            await session.commit()
            return True

    async def get_by_client(self, client_id: str) -> list[Billing]:
        """Get all billing assigned to a specific client"""
        async with AsyncSession(self.engine) as session:
            statement = select(Billing).where(Billing.client_id == client_id)
            result = await session.exec(statement)
            return list(result.all())

    async def get_unassigned(self) -> list[Billing]:
        """Get all unassigned billing"""
        async with AsyncSession(self.engine) as session:
            statement = select(Billing).where(Billing.client_id == None)
            result = await session.exec(statement)
            return list(result.all())

    async def get_by_tier(self, billing_tier: str) -> list[Billing]:
        """Get all billing of a specific tier"""
        async with AsyncSession(self.engine) as session:
            statement = select(Billing).where(Billing.billing_tier == billing_tier)
            result = await session.exec(statement)
            return list(result.all())
