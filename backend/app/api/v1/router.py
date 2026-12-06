from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.health import router as health_router
from app.api.v1.knowledge_base import router as kb_router
from app.api.v1.observability import router as observability_router
from app.api.v1.organizations import router as organizations_router
from app.api.v1.purchase_orders import router as purchase_orders_router
from app.api.v1.purchase_requests import router as purchase_requests_router
from app.api.v1.quotations import router as quotations_router
from app.api.v1.suppliers import router as suppliers_router
from app.api.v1.users import router as users_router
from app.api.v1.workflows import router as workflows_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(organizations_router)
api_router.include_router(users_router)
api_router.include_router(suppliers_router)
api_router.include_router(purchase_requests_router)
api_router.include_router(quotations_router)
api_router.include_router(kb_router)
api_router.include_router(workflows_router)
api_router.include_router(purchase_orders_router)
api_router.include_router(dashboard_router)
api_router.include_router(observability_router)
