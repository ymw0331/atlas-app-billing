from loguru import logger

from atlas_shared_app.utils.app_utils.app import create_app
from app.settings.settings import settings


app = create_app(settings=settings)

logger.info("===== Application is starting.")

# routes
from app.apis.billing_apis import register_billing_apis

register_billing_apis(app, prefix=settings.api_prefix)


logger.info("===== Application has started successfully.")
