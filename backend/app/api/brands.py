from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from ..models import get_db
from ..services.data_service import BrandService
from ..schemas import BrandOut

router = APIRouter(prefix="/api/brands", tags=["brands"])

@router.get("/", response_model=List[BrandOut])
def get_brands(db: Session = Depends(get_db)):
    """获取所有品牌列表"""
    service = BrandService(db)
    return service.get_all_brands()

@router.get("/statistics")
def get_brand_statistics(db: Session = Depends(get_db)):
    """获取品牌统计数据"""
    service = BrandService(db)
    return {"data": service.get_brand_statistics()}
