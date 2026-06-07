from enum import StrEnum
from pydantic_settings import SettingsConfigDict
from app.entities.billing import Billing
from atlas_shared_app.entities.atlas_base_enums import AppEnum
from atlas_shared_app.entities.atlas_base_model import AtlasEntityStatusReq
from atlas_shared_app.settings.atlas_settings import AtlasSettings
from atlas_shared_app.settings.atlas_case_settings import AtlasCaseSettings

class CaseType(StrEnum):
    CREATE_BILLING = "CREATE_BILLING"
    UPDATE_BILLING = "UPDATE_BILLING"
    UPDATE_BILLING_STATUS = "UPDATE_BILLING_STATUS"
    DELETE_BILLING = "DELETE_BILLING"

class EntityType(StrEnum):
    BILLING = "BILLING"

class Settings(AtlasSettings):
    app_id: str = AppEnum.ATLAS_APP_BILLING
    api_prefix: str = "/billing"

    case_settings: AtlasCaseSettings = AtlasCaseSettings(
        case_types={
            CaseType.CREATE_BILLING: Billing,
            CaseType.UPDATE_BILLING: Billing,
            CaseType.UPDATE_BILLING_STATUS: AtlasEntityStatusReq,
            CaseType.DELETE_BILLING: Billing,
        },
    )

    # This tells pydantic to read from .env file
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True, extra="ignore", env_nested_delimiter="__")

settings = Settings()
