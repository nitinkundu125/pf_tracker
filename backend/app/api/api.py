from fastapi import APIRouter
from app.api.endpoints import portfolio, import_api, analytics

api_router = APIRouter()
api_router.include_router(portfolio.router, prefix="/portfolio", tags=["portfolio"])
api_router.include_router(import_api.router, prefix="/import", tags=["import"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
