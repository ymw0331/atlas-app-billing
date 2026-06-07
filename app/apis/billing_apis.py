from typing import Optional
from fastapi import APIRouter, FastAPI, HTTPException, Query, Request
from loguru import logger
from pydantic import BaseModel, ConfigDict

from atlas_shared_app.database.atlas_asyncdb import get_engine
from atlas_shared_app.settings.atlas_settings import get_user_settings
from atlas_shared_app.services.atlas_user_service import AtlasUserService

from app.entities import BillingReq, BillingRes
from app.services import BillingService

router = APIRouter(prefix="/billing/v1", tags=["billing"])


def register_billing_apis(app: FastAPI, prefix: str):
    logger.info("Register billing APIs with the FastAPI app")
    app.include_router(router, prefix=prefix)


class BillingUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    billing_tier: Optional[str] = None
    amount: Optional[float] = None
    client_id: Optional[str] = None
    client_name: Optional[str] = None


@router.post("/", response_model=BillingRes, status_code=201)
async def create_billing(
    request: Request,
    payload: BillingReq,
):
    engine = await get_engine(request)
    user_service: AtlasUserService = AtlasUserService(get_user_settings(request))
    curr_user = user_service.get_user_from_request(request)
    service = BillingService(engine)

    return await service.create_billing(payload, curr_user)


@router.get("/{billing_id}", response_model=BillingRes)
async def get_billing(
    request: Request,
    billing_id: str,
):
    engine = await get_engine(request)
    service = BillingService(engine)
    billing = await service.get_billing_by_id(billing_id)
    if not billing:
        raise HTTPException(status_code=404, detail=f"Billing {billing_id} not found")
    return billing


@router.get("/", response_model=list[BillingRes])
async def list_billing(
    request: Request,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    billing_tier: Optional[str] = None,
    client_id: Optional[str] = None,
):
    engine = await get_engine(request)
    service = BillingService(engine)
    return await service.get_all_billing(
        skip=skip,
        limit=limit,
        billing_tier=billing_tier,
        client_id=client_id,
    )


@router.put("/{billing_id}", response_model=BillingRes)
async def update_billing(
    request: Request,
    billing_id: str,
    payload: BillingUpdate,
):
    engine = await get_engine(request)
    user_service: AtlasUserService = AtlasUserService(get_user_settings(request))
    curr_user = user_service.get_user_from_request(request)
    service = BillingService(engine)

    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    try:
        updated = await service.update_billing(billing_id, update_data, curr_user)
        if not updated:
            raise HTTPException(status_code=404, detail=f"Billing {billing_id} not found")
        return updated
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{billing_id}", status_code=204)
async def delete_billing(
    request: Request,
    billing_id: str,
):
    engine = await get_engine(request)
    user_service: AtlasUserService = AtlasUserService(get_user_settings(request))
    curr_user = user_service.get_user_from_request(request)
    service = BillingService(engine)

    success = await service.delete_billing(billing_id, curr_user)
    if not success:
        raise HTTPException(status_code=404, detail=f"Billing {billing_id} not found")
    return None


@router.get("/client/{client_id}", response_model=list[BillingRes])
async def get_billing_by_client(
    request: Request,
    client_id: str,
):
    engine = await get_engine(request)
    service = BillingService(engine)
    return await service.get_billing_by_client(client_id)


@router.get("/unassigned/list", response_model=list[BillingRes])
async def get_unassigned_billing(
    request: Request,
):
    engine = await get_engine(request)
    service = BillingService(engine)
    return await service.get_unassigned_billing()
