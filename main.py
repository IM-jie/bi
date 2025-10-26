from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn
from typing import List, Dict, Any
import json
from contextlib import asynccontextmanager

from models.chart import ChartConfig, ChartType, FieldMapping
from services.chart_service import ChartService
from services.data_service import DataService
from api.chart_api import chart_router
from api.data_api import data_router
from api.demo_api import demo_router
from api.dataset_api import dataset_router
from database import init_db, close_db
from services.redis_service import redis_service

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库和Redis
    await init_db()
    await redis_service.connect()
    yield
    # 关闭时清理数据库和Redis连接
    await close_db()
    await redis_service.disconnect()

app = FastAPI(
    title="BI Chart API",
    description="一个支持多种图表类型的BI数据可视化API",
    version="1.0.0",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chart_router, prefix="/api/charts", tags=["charts"])
app.include_router(data_router, prefix="/api/data", tags=["data"])
app.include_router(demo_router, prefix="/api/demo", tags=["demo"])
app.include_router(dataset_router, prefix="/api/datasets", tags=["datasets"])

# 静态文件服务
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """返回主页面"""
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "message": "BI Chart API is running"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
