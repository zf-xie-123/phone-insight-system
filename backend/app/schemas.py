from pydantic import BaseModel
from typing import List, Optional
from datetime import date, datetime

class BrandBase(BaseModel):
    name: str
    name_cn: Optional[str] = None

class BrandOut(BrandBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True

class PriceHistoryBase(BaseModel):
    price: float
    record_date: date

class PriceHistoryOut(PriceHistoryBase):
    id: int

    class Config:
        from_attributes = True

class PhoneBase(BaseModel):
    brand_id: int
    name: str
    name_cn: Optional[str] = None
    model: Optional[str] = None
    release_date: Optional[date] = None
    current_price: Optional[float] = None
    currency: str = "CNY"
    chip: Optional[str] = None
    ram: Optional[str] = None
    storage: Optional[str] = None
    screen_size: Optional[float] = None
    battery_capacity: Optional[int] = None
    rear_camera: Optional[str] = None
    front_camera: Optional[str] = None
    support_5g: bool = False
    product_url: Optional[str] = None
    image_url: Optional[str] = None

class PhoneOut(PhoneBase):
    id: int
    is_active: bool
    brand: Optional[BrandOut] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PhoneListResponse(BaseModel):
    data: List[PhoneOut]
    total: int
    skip: int
    limit: int
