from __future__ import annotations
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, func
from typing import List, Optional, Tuple
from datetime import date, datetime, timedelta
from ..models import Brand, Phone, PriceHistory, Service, Spare

class PhoneService:
    """手机数据服务"""
    def __init__(self, db: Session):
        self.db = db

    def get_phones(
        self,
        brand_id: Optional[int] = None,
        keyword: Optional[str] = None,
        price_min: Optional[float] = None,
        price_max: Optional[float] = None,
        chip: Optional[str] = None,
        storage: Optional[str] = None,
        support_5g: Optional[bool] = None,
        release_start: Optional[date] = None,
        release_end: Optional[date] = None,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[Phone], int]:
        """获取手机列表，支持多条件筛选"""
        query = self.db.query(Phone).filter(Phone.is_active == True)

        if brand_id:
            query = query.filter(Phone.brand_id == brand_id)

        if keyword:
            keyword = f"%{keyword}%"
            query = query.filter(
                or_(
                    Phone.name.like(keyword),
                    Phone.name_cn.like(keyword),
                    Phone.model.like(keyword)
                )
            )

        if price_min is not None:
            query = query.filter(Phone.current_price >= price_min)

        if price_max is not None:
            query = query.filter(Phone.current_price <= price_max)

        if chip:
            query = query.filter(Phone.chip.like(f"%{chip}%"))

        if storage:
            query = query.filter(Phone.storage.like(f"%{storage}%"))

        if support_5g is not None:
            query = query.filter(Phone.support_5g == support_5g)

        if release_start:
            query = query.filter(Phone.release_date >= release_start)

        if release_end:
            query = query.filter(Phone.release_date <= release_end)

        total = query.count()
        phones = query.order_by(desc(Phone.release_date)).offset(skip).limit(limit).all()

        return phones, total

    def get_phone_by_id(self, phone_id: int) -> Optional[Phone]:
        """根据ID获取手机详情"""
        return self.db.query(Phone).filter(Phone.id == phone_id).first()

    def get_price_history(self, phone_id: int, days: int = 90) -> List[PriceHistory]:
        """获取手机价格历史"""
        start_date = date.today() - timedelta(days=days)
        return self.db.query(PriceHistory).filter(
            and_(
                PriceHistory.phone_id == phone_id,
                PriceHistory.record_date >= start_date
            )
        ).order_by(PriceHistory.record_date).all()

    def get_price_trends(self, phone_ids: List[int], days: int = 90) -> dict:
        """获取多机型价格趋势数据"""
        start_date = date.today() - timedelta(days=days)
        result = {}

        for phone_id in phone_ids:
            phone = self.get_phone_by_id(phone_id)
            if phone:
                history = self.db.query(PriceHistory).filter(
                    and_(
                        PriceHistory.phone_id == phone_id,
                        PriceHistory.record_date >= start_date
                    )
                ).order_by(PriceHistory.record_date).all()

                result[phone_id] = {
                    "name": phone.name,
                    "history": [
                        {"date": h.record_date.isoformat(), "price": float(h.price)}
                        for h in history
                    ]
                }

        return result

    def get_comparison_data(self, phone_ids: List[int]) -> List[dict]:
        """获取多机型对比数据"""
        phones = self.db.query(Phone).filter(Phone.id.in_(phone_ids)).all()
        result = []

        for phone in phones:
            result.append({
                "id": phone.id,
                "brand": phone.brand.name if phone.brand else "",
                "name": phone.name,
                "price": float(phone.current_price) if phone.current_price else 0,
                "chip": phone.chip,
                "ram": phone.ram,
                "storage": phone.storage,
                "screen_size": float(phone.screen_size) if phone.screen_size else 0,
                "battery_capacity": phone.battery_capacity,
                "rear_camera": phone.rear_camera,
                "front_camera": phone.front_camera,
                "support_5g": phone.support_5g,
                "release_date": phone.release_date.isoformat() if phone.release_date else None,
                "image_url": phone.image_url
            })

        return result

class BrandService:
    """品牌数据服务"""
    def __init__(self, db: Session):
        self.db = db

    def get_all_brands(self, only_active: bool = True) -> List[Brand]:
        """获取所有品牌"""
        query = self.db.query(Brand)
        if only_active:
            query = query.filter(Brand.is_active == True)
        return query.order_by(Brand.name).all()

    def get_brand_by_id(self, brand_id: int) -> Optional[Brand]:
        """根据ID获取品牌"""
        return self.db.query(Brand).filter(Brand.id == brand_id).first()

    def get_brand_statistics(self) -> List[dict]:
        """获取品牌统计数据"""
        result = self.db.query(
            Brand.id,
            Brand.name,
            Brand.name_cn,
            func.count(Phone.id).label('phone_count')
        ).outerjoin(Phone).filter(
            and_(
                Brand.is_active == True,
                Phone.is_active == True
            )
        ).group_by(Brand.id).all()

        return [
            {
                "id": r.id,
                "name": r.name,
                "name_cn": r.name_cn,
                "phone_count": r.phone_count
            }
            for r in result
        ]

class ServiceProductService:
    """服务产品服务"""
    def __init__(self, db: Session):
        self.db = db

    def get_services(
        self,
        brand_id: Optional[int] = None,
        service_type: Optional[str] = None,
        phone_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[Service], int]:
        """获取服务产品列表"""
        query = self.db.query(Service).filter(Service.is_active == True)

        if brand_id:
            query = query.filter(Service.brand_id == brand_id)

        if service_type:
            query = query.filter(Service.type == service_type)

        if phone_id:
            query = query.filter(
                or_(Service.phone_id == phone_id, Service.phone_id == None)
            )

        total = query.count()
        services = query.order_by(desc(Service.created_at)).offset(skip).limit(limit).all()

        return services, total

class SpareService:
    """备件服务"""
    def __init__(self, db: Session):
        self.db = db

    def get_spares(
        self,
        brand_id: Optional[int] = None,
        spare_type: Optional[str] = None,
        phone_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 50
    ) -> Tuple[List[Spare], int]:
        """获取备件列表"""
        query = self.db.query(Spare).filter(Spare.is_active == True)

        if brand_id:
            query = query.filter(Spare.brand_id == brand_id)

        if spare_type:
            query = query.filter(Spare.type == spare_type)

        if phone_id:
            query = query.filter(
                or_(Spare.phone_id == phone_id, Spare.phone_id == None)
            )

        total = query.count()
        spares = query.order_by(desc(Spare.created_at)).offset(skip).limit(limit).all()

        return spares, total

class StatisticsService:
    """统计数据服务"""
    def __init__(self, db: Session):
        self.db = db

    def get_dashboard_stats(self) -> dict:
        """获取仪表板统计数据"""
        brand_count = self.db.query(Brand).filter(Brand.is_active == True).count()
        phone_count = self.db.query(Phone).filter(Phone.is_active == True).count()
        service_count = self.db.query(Service).filter(Service.is_active == True).count()
        spare_count = self.db.query(Spare).filter(Spare.is_active == True).count()

        avg_price = self.db.query(func.avg(Phone.current_price)).filter(
            Phone.is_active == True
        ).scalar()

        return {
            "brand_count": brand_count,
            "phone_count": phone_count,
            "service_count": service_count,
            "spare_count": spare_count,
            "avg_price": float(avg_price) if avg_price else 0
        }

    def get_price_distribution(self) -> List[dict]:
        """获取价格分布数据"""
        ranges = [
            (0, 2000),
            (2000, 4000),
            (4000, 6000),
            (6000, 8000),
            (8000, 10000),
            (10000, None)
        ]

        result = []
        for min_price, max_price in ranges:
            query = self.db.query(func.count(Phone.id)).filter(Phone.is_active == True)
            if min_price is not None:
                query = query.filter(Phone.current_price >= min_price)
            if max_price is not None:
                query = query.filter(Phone.current_price < max_price)

            count = query.scalar()

            label = f"{min_price}-{max_price}" if max_price else f"{min_price}+"
            result.append({
                "range": label,
                "count": count
            })

        return result
