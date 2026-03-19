from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..models import get_db
from ..services.data_service import StatisticsService

router = APIRouter(prefix="/api/statistics", tags=["statistics"])

@router.get("/dashboard")
def get_dashboard_statistics(db: Session = Depends(get_db)):
    """获取仪表板统计数据"""
    service = StatisticsService(db)
    stats = service.get_dashboard_stats()
    return {"data": stats}

@router.get("/price-distribution")
def get_price_distribution(db: Session = Depends(get_db)):
    """获取价格分布数据"""
    service = StatisticsService(db)
    distribution = service.get_price_distribution()
    return {"data": distribution}
