from typing import Optional
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncEngine

from atlas_shared_app.entities.atlas_user import AtlasUserRes
from atlas_shared_app.entities.atlas_history import AtlasHistoryBase
from atlas_shared_app.services.atlas_history_service import AtlasHistoryService

from app.entities import Billing, BillingReq
from app.repositories import BillingRepository

ENTITY_TYPE = "BILLING"


class BillingService:
    """Service class for Billing business logic"""

    def __init__(self, engine: AsyncEngine):
        self.engine = engine
        self.repository = BillingRepository(engine)

    async def create_billing(self, billing_data: BillingReq, curr_user: AtlasUserRes) -> Billing:
        """Create a new billing with generated UUID"""
        billing = Billing(
            **billing_data.model_dump(),
            billing_id=str(uuid4()),
            creater_id=curr_user.user_id,
            creater_name=curr_user.user_name,
            updater_id=curr_user.user_id,
            updater_name=curr_user.user_name
        )

        created_billing = await self.repository.create(billing)

        # Log history
        history = AtlasHistoryBase(
            entity_type=ENTITY_TYPE,
            entity_id=created_billing.billing_id,
            action="CREATE",
            description=f"Billing [{created_billing.billing_id}] created with tier {created_billing.billing_tier}, amount {created_billing.amount}",
            internal_only=True
        )
        history_service = AtlasHistoryService(self.engine)
        await history_service.create_silently(history, curr_user)

        return created_billing

    async def get_billing_by_id(self, billing_id: str) -> Optional[Billing]:
        """Get a billing by ID"""
        return await self.repository.get_by_id(billing_id)

    async def get_all_billing(
        self,
        skip: int = 0,
        limit: int = 100,
        billing_tier: Optional[str] = None,
        client_id: Optional[str] = None
    ) -> list[Billing]:
        """Get all billing with optional filtering"""
        return await self.repository.get_all(
            skip=skip,
            limit=limit,
            billing_tier=billing_tier,
            client_id=client_id
        )

    async def update_billing(
        self,
        billing_id: str,
        billing_data: dict,
        curr_user: AtlasUserRes
    ) -> Optional[Billing]:
        """Update a billing"""
        existing_billing = await self.repository.get_by_id(billing_id)
        if not existing_billing:
            return None

        # Add updater info
        billing_data["updater_id"] = curr_user.user_id
        billing_data["updater_name"] = curr_user.user_name

        updated_billing = await self.repository.update(billing_id, billing_data)

        # Log history
        if updated_billing:
            history = AtlasHistoryBase(
                entity_type=ENTITY_TYPE,
                entity_id=billing_id,
                action="UPDATE",
                description=f"Billing [{billing_id}] updated",
                internal_only=True
            )
            history_service = AtlasHistoryService(self.engine)
            await history_service.create_silently(history, curr_user)

        return updated_billing

    async def delete_billing(self, billing_id: str, curr_user: AtlasUserRes) -> bool:
        """Delete a billing"""
        existing_billing = await self.repository.get_by_id(billing_id)
        result = await self.repository.delete(billing_id)

        # Log history
        if existing_billing and result:
            history = AtlasHistoryBase(
                entity_type=ENTITY_TYPE,
                entity_id=billing_id,
                action="DELETE",
                description=f"Billing [{billing_id}] deleted (was tier: {existing_billing.billing_tier}, amount: {existing_billing.amount})",
                internal_only=True
            )
            history_service = AtlasHistoryService(self.engine)
            await history_service.create_silently(history, curr_user)

        return result

    async def get_billing_by_client(self, client_id: str) -> list[Billing]:
        """Get all billing assigned to a specific client"""
        return await self.repository.get_by_client(client_id)

    async def get_unassigned_billing(self) -> list[Billing]:
        """Get all unassigned billing"""
        return await self.repository.get_unassigned()

    async def get_billing_by_tier(self, billing_tier: str) -> list[Billing]:
        """Get all billing of a specific tier"""
        return await self.repository.get_by_tier(billing_tier)
