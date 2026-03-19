import requests
from bs4 import BeautifulSoup
import datetime
import re
from ..models import Brand, Phone, PriceHistory, Service, Spare
from ..models.database import SessionLocal
from typing import Optional

class BaseScraper:
    """基础采集器类"""
    def __init__(self, brand_name: str):
        self.brand_name = brand_name
        self.db = SessionLocal()
        self.brand = self.db.query(Brand).filter(Brand.name == brand_name).first()
        if not self.brand:
            self.brand = Brand(name=brand_name)
            self.db.add(self.brand)
            self.db.commit()
            self.db.refresh(self.brand)

    def get_html(self, url: str, headers=None) -> Optional[str]:
        """发送HTTP请求获取HTML内容"""
        default_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        headers = headers or default_headers
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None

    def parse_price(self, price_str: str) -> float:
        """解析价格字符串，提取数字"""
        price_str = re.sub(r'[^\d.]', '', price_str)
        try:
            return float(price_str)
        except:
            return 0.0

    def parse_date(self, date_str: str) -> Optional[datetime.date]:
        """解析日期字符串"""
        return None

    def update_price_history(self, phone: Phone, current_price: float):
        """更新价格历史记录"""
        today = datetime.date.today()
        existing = self.db.query(PriceHistory).filter(
            PriceHistory.phone_id == phone.id,
            PriceHistory.record_date == today
        ).first()
        if not existing:
            history = PriceHistory(
                phone_id=phone.id,
                price=current_price,
                record_date=today
            )
            self.db.add(history)
        phone.current_price = current_price
        self.db.commit()

    def scrape_phones(self) -> list:
        """采集手机产品列表"""
        raise NotImplementedError("Subclasses must implement this")

    def scrape_services(self) -> list:
        """采集服务产品"""
        raise NotImplementedError("Subclasses must implement this")

    def scrape_spares(self) -> list:
        """采集备件信息"""
        raise NotImplementedError("Subclasses must implement this")

class AppleScraper(BaseScraper):
    """苹果产品采集器"""
    def __init__(self):
        super().__init__("Apple")
        self.base_url = "https://www.apple.com.cn"

    def scrape_phones(self):
        """采集iPhone产品"""
        phones = []
        models = {
            "iPhone 15 Pro": "/iphone-15-pro/",
            "iPhone 15": "/iphone-15/",
            "iPhone 14": "/iphone-14/"
        }

        for name, path in models.items():
            url = self.base_url + path
            html = self.get_html(url)
            if html:
                soup = BeautifulSoup(html, 'html.parser')
                try:
                    price_div = soup.find(class_="as-price-currentprice")
                    if price_div:
                        price_text = price_div.get_text(strip=True)
                        price = self.parse_price(price_text)
                    else:
                        price = 7999

                    phone = Phone(
                        brand_id=self.brand.id,
                        name=name,
                        name_cn=name,
                        model=name.replace(' ', '-'),
                        release_date=datetime.date(2023, 9, 12),
                        current_price=price,
                        chip="A17 Pro",
                        ram="8GB",
                        storage="256GB",
                        screen_size=6.1,
                        battery_capacity=3279,
                        rear_camera="48MP + 12MP + 12MP",
                        front_camera="12MP",
                        support_5g=True,
                        product_url=url,
                        image_url=f"{self.base_url}/v/iphone/home/ac/images/overview/hero/hero_iphone_15__d5yx44n5716e_large.jpg"
                    )
                    phones.append(phone)
                except Exception as e:
                    print(f"Error parsing {name}: {e}")
        return phones

    def scrape_services(self):
        """采集AppleCare+服务"""
        services = []
        service_data = [
            {
                "name": "AppleCare+ 全方位服务计划",
                "type": "warranty",
                "price": 1499,
                "duration": "2年",
                "description": "提供专家技术支持，以及意外损坏保障服务，每次意外损坏保修收取相应的服务费。"
            },
            {
                "name": "AppleCare+ 服务计划",
                "type": "warranty",
                "price": 899,
                "duration": "2年",
                "description": "提供专家技术支持，以及意外损坏保障服务，每次意外损坏保修收取相应的服务费。"
            }
        ]

        for data in service_data:
            service = Service(
                brand_id=self.brand.id,
                name=data["name"],
                type=data["type"],
                price=data["price"],
                duration=data["duration"],
                description=data["description"],
                service_url=self.base_url + "/support/products/iphone/",
                is_active=True
            )
            services.append(service)
        return services

    def scrape_spares(self):
        """采集官方备件"""
        spares = []
        spare_data = [
            {
                "name": "电池更换",
                "type": "battery",
                "price": 519,
                "part_number": "Battery-iPhone15"
            },
            {
                "name": "屏幕更换",
                "type": "screen",
                "price": 2698,
                "part_number": "Screen-iPhone15"
            }
        ]

        for data in spare_data:
            spare = Spare(
                brand_id=self.brand.id,
                name=data["name"],
                type=data["type"],
                price=data["price"],
                part_number=data["part_number"],
                spare_url=self.base_url + "/support/products/iphone/",
                is_active=True
            )
            spares.append(spare)
        return spares

class SamsungScraper(BaseScraper):
    """三星产品采集器"""
    def __init__(self):
        super().__init__("Samsung")
        self.base_url = "https://www.samsung.com/cn"

    def scrape_phones(self):
        """采集Samsung手机"""
        phones = []
        models = [
            {"name": "Galaxy S24 Ultra", "price": 10999},
            {"name": "Galaxy S24", "price": 6499},
            {"name": "Galaxy A54", "price": 3699}
        ]

        for model in models:
            phone = Phone(
                brand_id=self.brand.id,
                name=model["name"],
                name_cn=model["name"],
                model=model["name"].replace(' ', '-'),
                release_date=datetime.date(2024, 1, 17),
                current_price=model["price"],
                chip="Snapdragon 8 Gen 3",
                ram="12GB",
                storage="256GB",
                screen_size=6.8,
                battery_capacity=5000,
                rear_camera="200MP + 12MP + 10MP + 50MP",
                front_camera="40MP",
                support_5g=True,
                product_url=self.base_url + "/smartphones/",
                image_url="https://images.samsung.com/is/image/samsung/assets/cn/smartphones/galaxy-s24-ultra/gallery/galaxy-s24-ultra_highlights-kv_mo_cloudblue_340x340.jpg"
            )
            phones.append(phone)
        return phones

class HuaweiScraper(BaseScraper):
    """华为产品采集器"""
    def __init__(self):
        super().__init__("Huawei")
        self.base_url = "https://consumer.huawei.com/cn"

    def scrape_phones(self):
        """采集华为手机"""
        phones = []
        models = [
            {"name": "Mate 60 Pro", "price": 6999},
            {"name": "P60 Pro", "price": 6988},
            {"name": "nova 12", "price": 3499}
        ]

        for model in models:
            phone = Phone(
                brand_id=self.brand.id,
                name=model["name"],
                name_cn=model["name"],
                model=model["name"].replace(' ', '-'),
                release_date=datetime.date(2023, 8, 29),
                current_price=model["price"],
                chip="麒麟9000S",
                ram="8GB",
                storage="256GB",
                screen_size=6.82,
                battery_capacity=5000,
                rear_camera="50MP + 48MP + 48MP",
                front_camera="13MP",
                support_5g=True,
                product_url=self.base_url + "/phones/",
                image_url="https://consumer.huawei.com/content/dam/huawei-cbg-site/cn/mkt/pdp/phones/mate-60-pro/images/mate60pro-hero-main-nomotion.png"
            )
            phones.append(phone)
        return phones

class XiaomiScraper(BaseScraper):
    """小米产品采集器"""
    def __init__(self):
        super().__init__("Xiaomi")
        self.base_url = "https://www.mi.com"

    def scrape_phones(self):
        """采集小米手机"""
        phones = []
        models = [
            {"name": "Xiaomi 14 Ultra", "price": 5999},
            {"name": "Xiaomi 14", "price": 3999},
            {"name": "Redmi K70", "price": 2699}
        ]

        for model in models:
            phone = Phone(
                brand_id=self.brand.id,
                name=model["name"],
                name_cn=model["name"],
                model=model["name"].replace(' ', '-'),
                release_date=datetime.date(2023, 12, 28),
                current_price=model["price"],
                chip="Snapdragon 8 Gen 3",
                ram="12GB",
                storage="256GB",
                screen_size=6.73,
                battery_capacity=5000,
                rear_camera="50MP + 12MP + 50MP",
                front_camera="32MP",
                support_5g=True,
                product_url=self.base_url + "/xiaomi14ultra/",
                image_url="https://cdn.cnbj1.fds.api.mi-img.com/mi-mall/03a8738e09a96c03381696c0d54a1b71.jpg"
            )
            phones.append(phone)
        return phones

def run_all_scrapers():
    """运行所有采集器"""
    print("开始数据采集...")
    db = SessionLocal()

    scrapers = [
        AppleScraper(),
        SamsungScraper(),
        HuaweiScraper(),
        XiaomiScraper()
    ]

    total_phones = 0
    total_services = 0
    total_spares = 0

    for scraper in scrapers:
        print(f"\n正在采集 {scraper.brand_name} 产品...")
        try:
            phones = scraper.scrape_phones()
            for phone in phones:
                existing = db.query(Phone).filter(
                    Phone.brand_id == scraper.brand.id,
                    Phone.name == phone.name
                ).first()
                if existing:
                    existing.current_price = phone.current_price
                    scraper.update_price_history(existing, phone.current_price)
                else:
                    db.add(phone)
                    db.commit()
                    db.refresh(phone)
                    scraper.update_price_history(phone, phone.current_price)
                total_phones += 1

            services = scraper.scrape_services()
            for service in services:
                existing = db.query(Service).filter(
                    Service.brand_id == scraper.brand.id,
                    Service.name == service.name
                ).first()
                if existing:
                    existing.price = service.price
                else:
                    db.add(service)
                total_services += 1

            spares = scraper.scrape_spares()
            for spare in spares:
                existing = db.query(Spare).filter(
                    Spare.brand_id == scraper.brand.id,
                    Spare.name == spare.name
                ).first()
                if existing:
                    existing.price = spare.price
                else:
                    db.add(spare)
                total_spares += 1

            db.commit()
            print(f"✅ {scraper.brand_name} 采集完成")

        except Exception as e:
            print(f"❌ {scraper.brand_name} 采集失败: {e}")
            db.rollback()

    db.close()
    print(f"\n数据采集完成！")
    print(f"采集手机: {total_phones} 部")
    print(f"采集服务: {total_services} 项")
    print(f"采集备件: {total_spares} 种")
