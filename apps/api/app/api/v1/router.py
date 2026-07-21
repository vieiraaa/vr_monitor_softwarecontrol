from fastapi import APIRouter

from app.api.v1.alerts import router as alerts_router
from app.api.v1.auth import router as auth_router
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.infra_map import router as infra_map_router
from app.api.v1.metrics import router as metrics_router
from app.api.v1.reports import router as reports_router
from app.api.v1.servers import router as servers_router
from app.api.v1.users import router as users_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(servers_router)
api_router.include_router(metrics_router)
api_router.include_router(dashboard_router)
api_router.include_router(alerts_router)
api_router.include_router(users_router)
api_router.include_router(infra_map_router)
api_router.include_router(reports_router)
