"""InvoSync API v1 Router Aggregator."""

from fastapi import APIRouter
from app.api.v1.upload import router as upload_router
from app.api.v1.mapping import router as mapping_router
from app.api.v1.reconcile import router as reconcile_router
from app.api.v1.reports import router as reports_router

api_v1_router = APIRouter()

api_v1_router.include_router(upload_router)
api_v1_router.include_router(mapping_router)
api_v1_router.include_router(reconcile_router)
api_v1_router.include_router(reports_router)

__all__ = ["api_v1_router"]
