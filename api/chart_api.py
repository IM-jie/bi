from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from models.chart import ChartConfig, ChartConfigCreate, ChartConfigUpdate
from services.chart_service import chart_service
from utils.validators import ValidationError

chart_router = APIRouter()

@chart_router.post("/", response_model=ChartConfig)
async def create_chart(chart_data: ChartConfigCreate):
    """创建图表配置"""
    try:
        chart = await chart_service.create_chart(chart_data)
        return chart
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"创建图表失败: {str(e)}")

@chart_router.get("/", response_model=List[ChartConfig])
async def get_charts(
    name: Optional[str] = Query(None, description="按名称搜索"),
    chart_type: Optional[str] = Query(None, description="按图表类型筛选")
):
    """获取图表列表"""
    try:
        charts = await chart_service.search_charts(name=name, chart_type=chart_type)
        return charts
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取图表列表失败: {str(e)}")

@chart_router.get("/{chart_id}", response_model=ChartConfig)
async def get_chart(chart_id: int):
    """获取单个图表配置"""
    chart = await chart_service.get_chart(chart_id)
    if not chart:
        raise HTTPException(status_code=404, detail="图表不存在")
    return chart

@chart_router.put("/{chart_id}", response_model=ChartConfig)
async def update_chart(chart_id: int, chart_data: ChartConfigUpdate):
    """更新图表配置"""
    chart = await chart_service.update_chart(chart_id, chart_data)
    if not chart:
        raise HTTPException(status_code=404, detail="图表不存在")
    return chart

@chart_router.delete("/{chart_id}")
async def delete_chart(chart_id: int):
    """删除图表配置"""
    success = await chart_service.delete_chart(chart_id)
    if not success:
        raise HTTPException(status_code=404, detail="图表不存在")
    return {"message": "图表删除成功"}

@chart_router.get("/{chart_id}/preview")
async def preview_chart_config(chart_id: int):
    """预览图表配置（不获取数据）"""
    chart = await chart_service.get_chart(chart_id)
    if not chart:
        raise HTTPException(status_code=404, detail="图表不存在")
    
    return {
        "chart_id": chart.id,
        "name": chart.name,
        "description": chart.description,
        "chart_type": chart.chart_type,
        "data_source": chart.data_source,
        "field_mapping": chart.field_mapping,
        "chart_options": chart.chart_options
    }
