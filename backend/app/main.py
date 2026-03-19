from fastapi import FastAPI, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
import datetime
import os
from .api import api_router
from .models import init_db
from .services.scraper import run_all_scrapers
from .services.export import PDFExporter, ExcelExporter
from .models.database import SessionLocal
from .services.data_service import PhoneService

app = FastAPI(
    title="手机洞察报告系统",
    description="专业的手机产品数据采集与分析平台",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

app.include_router(api_router)

# 初始化数据库
@app.on_event("startup")
def startup():
    init_db()
    # 创建调度器
    scheduler = AsyncIOScheduler()
    # 每天凌晨2点自动运行采集
    scheduler.add_job(
        run_all_scrapers,
        CronTrigger(hour=2, minute=0),
        id="daily_scrape",
        name="每日自动数据采集"
    )
    scheduler.start()
    print("定时任务调度器已启动")
    # 第一次启动时立即采集一次
    run_all_scrapers()

@app.get("/api/health")
def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.datetime.now().isoformat(),
        "version": "1.0.0"
    }

@app.get("/api/scraper/status")
def get_scraper_status():
    """获取采集任务状态"""
    try:
        db = SessionLocal()
        phones = db.query(PhoneService).count()
        return {
            "status": "idle",
            "last_run": datetime.datetime.now().isoformat(),
            "phone_count": phones
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }

@app.post("/api/scraper/run")
async def run_scraper_background(background_tasks: BackgroundTasks):
    """后台运行数据采集"""
    background_tasks.add_task(run_all_scrapers)
    return {"status": "started"}

@app.get("/api/scraper/run")
def run_scraper():
    """立即运行数据采集"""
    run_all_scrapers()
    return {"status": "completed"}

@app.post("/api/export/pdf")
def export_pdf(phone_ids: list):
    """导出PDF报告"""
    try:
        exporter = PDFExporter(phone_ids)
        file_path = exporter.export()
        return FileResponse(
            file_path,
            media_type="application/pdf",
            filename=f"手机洞察报告_{datetime.date.today()}.pdf"
        )
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/export/excel")
def export_excel(phone_ids: list):
    """导出Excel数据"""
    try:
        exporter = ExcelExporter(phone_ids)
        file_path = exporter.export()
        return FileResponse(
            file_path,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=f"手机数据_{datetime.date.today()}.xlsx"
        )
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    print("启动手机洞察报告系统...")
    init_db()
    print("数据库初始化完成")
    run_all_scrapers()
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
