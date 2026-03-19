from fastapi import APIRouter
from .phones import router as phones_router
from .brands import router as brands_router
from .services import services_router, spares_router
from .statistics import router as statistics_router

api_router = APIRouter()

api_router.include_router(phones_router)
api_router.include_router(brands_router)
api_router.include_router(services_router)
api_router.include_router(spares_router)
api_router.include_router(statistics_router)
