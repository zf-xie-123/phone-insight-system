from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models import get_db
from ..services.data_service import ServiceProductService, SpareService

router = APIRouter(tags=["services"])

services_router = APIRouter(prefix="/api/services", tags=["services"])
spares_router = APIRouter(prefix="/api/spares", tags=["spares"])

@services_router.get("/")
def get_services(
    brand_id: Optional[int] = None,
    service_type: Optional[str] = None,
    phone_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """获取服务产品列表"""
    service = ServiceProductService(db)
    services, total = service.get_services(brand_id, service_type, phone_id, skip, limit)
    return {
        "data": services,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@spares_router.get("/")
def get_spares(
    brand_id: Optional[int] = None,
    spare_type: Optional[str] = None,
    phone_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """获取备件列表"""
    service = SpareService(db)
    spares, total = service.get_spares(brand_id, spare_type, phone_id, skip, limit)
    return {
        "data": spares,
        "total": total,
        "skip": skip,
        "limit": limit
    }
