from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
from ..models import get_db
from ..services.data_service import PhoneService
from ..schemas import PhoneOut, PhoneListResponse, PriceHistoryOut

router = APIRouter(prefix="/api/phones", tags=["phones"])

@router.get("/", response_model=PhoneListResponse)
def get_phones(
    brand_id: Optional[int] = None,
    keyword: Optional[str] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    chip: Optional[str] = None,
    storage: Optional[str] = None,
    support_5g: Optional[bool] = None,
    release_start: Optional[date] = None,
    release_end: Optional[date] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """获取手机列表，支持多条件筛选"""
    service = PhoneService(db)
    phones, total = service.get_phones(
        brand_id, keyword, price_min, price_max, chip, storage,
        support_5g, release_start, release_end, skip, limit
    )
    return PhoneListResponse(
        data=phones,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/{phone_id}", response_model=PhoneOut)
def get_phone_detail(
    phone_id: int,
    db: Session = Depends(get_db)
):
    """获取手机详情"""
    service = PhoneService(db)
    phone = service.get_phone_by_id(phone_id)
    if not phone:
        raise HTTPException(status_code=404, detail="Phone not found")
    return phone

@router.get("/{phone_id}/price-history", response_model=List[PriceHistoryOut])
def get_phone_price_history(
    phone_id: int,
    days: int = Query(90, ge=7, le=365),
    db: Session = Depends(get_db)
):
    """获取手机价格历史"""
    service = PhoneService(db)
    history = service.get_price_history(phone_id, days)
    return history

@router.post("/price-trends")
def get_price_trends(
    phone_ids: List[int],
    days: int = Query(90, ge=7, le=365),
    db: Session = Depends(get_db)
):
    """获取多机型价格趋势"""
    service = PhoneService(db)
    trends = service.get_price_trends(phone_ids, days)
    return {"data": trends}

@router.post("/comparison")
def get_phones_comparison(
    phone_ids: List[int],
    db: Session = Depends(get_db)
):
    """获取多机型参数对比数据"""
    service = PhoneService(db)
    comparison = service.get_comparison_data(phone_ids)
    return {"data": comparison}
