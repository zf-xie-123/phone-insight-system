from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, Text,
    ForeignKey, DECIMAL, Date
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import datetime

class Brand(Base):
    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True, nullable=False)
    name_cn = Column(String(50), index=True)
    official_url = Column(String(255))
    logo_url = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    phones = relationship("Phone", back_populates="brand")
    services = relationship("Service", back_populates="brand")
    spares = relationship("Spare", back_populates="brand")

class Phone(Base):
    __tablename__ = "phones"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"))
    name = Column(String(100), index=True)
    name_cn = Column(String(100), index=True)
    model = Column(String(50), index=True)
    release_date = Column(Date)
    current_price = Column(DECIMAL(10, 2))
    currency = Column(String(10), default="CNY")
    chip = Column(String(100), index=True)
    ram = Column(String(50))
    storage = Column(String(50), index=True)
    screen_size = Column(DECIMAL(3, 1))
    battery_capacity = Column(Integer)
    rear_camera = Column(String(200))
    front_camera = Column(String(200))
    support_5g = Column(Boolean, default=False)
    product_url = Column(String(255))
    image_url = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    brand = relationship("Brand", back_populates="phones")
    price_history = relationship("PriceHistory", back_populates="phone")
    services = relationship("Service", back_populates="phone")
    spares = relationship("Spare", back_populates="phone")

class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, index=True)
    phone_id = Column(Integer, ForeignKey("phones.id"))
    price = Column(DECIMAL(10, 2))
    record_date = Column(Date, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    phone = relationship("Phone", back_populates="price_history")

class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"))
    phone_id = Column(Integer, ForeignKey("phones.id"), nullable=True)
    name = Column(String(100), index=True)
    type = Column(String(50), index=True)
    description = Column(Text)
    price = Column(DECIMAL(10, 2))
    duration = Column(String(50))
    service_url = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    brand = relationship("Brand", back_populates="services")
    phone = relationship("Phone", back_populates="services")

class Spare(Base):
    __tablename__ = "spares"

    id = Column(Integer, primary_key=True, index=True)
    brand_id = Column(Integer, ForeignKey("brands.id"))
    phone_id = Column(Integer, ForeignKey("phones.id"), nullable=True)
    name = Column(String(100), index=True)
    type = Column(String(50), index=True)
    part_number = Column(String(100))
    price = Column(DECIMAL(10, 2))
    image_url = Column(String(255))
    spare_url = Column(String(255))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    brand = relationship("Brand", back_populates="spares")
    phone = relationship("Phone", back_populates="spares")

def init_db():
    """初始化数据库，创建基础品牌数据"""
    from .database import engine
    from .database import SessionLocal

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    default_brands = [
        {"name": "Apple", "name_cn": "苹果"},
        {"name": "Samsung", "name_cn": "三星"},
        {"name": "Huawei", "name_cn": "华为"},
        {"name": "Xiaomi", "name_cn": "小米"},
        {"name": "OPPO", "name_cn": "OPPO"},
        {"name": "vivo", "name_cn": "vivo"},
        {"name": "OnePlus", "name_cn": "一加"},
        {"name": "realme", "name_cn": "真我"},
        {"name": "Honor", "name_cn": "荣耀"}
    ]

    for brand_data in default_brands:
        existing = db.query(Brand).filter(Brand.name == brand_data["name"]).first()
        if not existing:
            db.add(Brand(**brand_data))

    db.commit()
    db.close()
