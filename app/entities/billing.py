from decimal import Decimal
from typing import Optional
from sqlmodel import Field, SQLModel

from atlas_shared_app.entities.atlas_base_model import AtlasBaseModel

class BillingBase(SQLModel):
    billing_id: str = Field(primary_key=True, max_length=50)
    billing_tier: str = Field(max_length=100)
    amount: Decimal = Field(max_digits=30, decimal_places=6) 
    client_id: Optional[str] = Field(default=None, max_length=50)
    client_name: Optional[str] = Field(default=None, max_length=500)

class Billing(AtlasBaseModel, BillingBase, table=True):
    pass

class BillingReq(SQLModel):
    billing_tier: str = Field(max_length=100)
    amount: Decimal = Field(max_digits=30, decimal_places=6) 
    client_id: Optional[str] = Field(default=None, max_length=50)
    client_name: Optional[str] = Field(default=None, max_length=500)

class BillingRes(AtlasBaseModel, BillingBase):
    pass
