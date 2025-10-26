from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from models.chart import ChartDataResponse
from services.chart_service import chart_service
from services.data_service import data_service
from services.redis_service import redis_service

data_router = APIRouter()

@data_router.get("/chart/{chart_id}", response_model=ChartDataResponse)
async def get_chart_data(chart_id: int):
    """获取图表数据"""
    try:
        # 获取图表配置
        chart_config = await chart_service.get_chart(chart_id)
        if not chart_config:
            raise HTTPException(status_code=404, detail="图表不存在")
        
        # 获取图表数据
        chart_data = await data_service.get_chart_data(chart_config)
        return chart_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取图表数据失败: {str(e)}")

@data_router.post("/chart/{chart_id}/refresh", response_model=ChartDataResponse)
async def refresh_chart_data(chart_id: int):
    """刷新图表数据"""
    try:
        # 获取图表配置
        chart_config = await chart_service.get_chart(chart_id)
        if not chart_config:
            raise HTTPException(status_code=404, detail="图表不存在")
        
        # 重新获取图表数据
        chart_data = await data_service.get_chart_data(chart_config)
        return chart_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"刷新图表数据失败: {str(e)}")

@data_router.get("/source/test")
async def test_data_source(
    url: str,
    method: str = "GET",
    headers: str = "{}",
    params: str = "{}",
    body: str = "{}",
    data_path: str = None
):
    """测试数据源连接"""
    try:
        import json
        
        # 解析参数
        headers_dict = json.loads(headers) if headers else {}
        params_dict = json.loads(params) if params else {}
        body_dict = json.loads(body) if body else None
        
        # 创建临时数据源配置
        from models.chart import DataSource
        temp_data_source = DataSource(
            url=url,
            method=method,
            headers=headers_dict,
            params=params_dict,
            body=body_dict,
            data_path=data_path
        )
        
        # 测试数据获取
        data = await data_service.fetch_data(temp_data_source)
        
        return {
            "success": True,
            "message": "数据源连接成功",
            "data_count": len(data),
            "sample_data": data[:3] if data else []  # 返回前3条数据作为示例
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": f"数据源连接失败: {str(e)}",
            "data_count": 0,
            "sample_data": []
        }

@data_router.get("/chart/{chart_id}/fields")
async def get_available_fields(chart_id: int):
    """获取图表数据源中可用的字段"""
    try:
        # 获取图表配置
        chart_config = await chart_service.get_chart(chart_id)
        if not chart_config:
            raise HTTPException(status_code=404, detail="图表不存在")
        
        # 获取原始数据
        raw_data = await data_service.fetch_data(chart_config.data_source)
        
        if not raw_data:
            return {"fields": [], "message": "数据源无数据"}
        
        # 提取所有字段
        fields = set()
        for item in raw_data:
            if isinstance(item, dict):
                fields.update(item.keys())
        
        return {
            "fields": sorted(list(fields)),
            "data_count": len(raw_data),
            "sample_data": raw_data[:2] if raw_data else []
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取字段信息失败: {str(e)}")

@data_router.post("/cache/clear")
async def clear_cache():
    """清除所有Redis缓存"""
    try:
        success = await redis_service.clear_all()
        if success:
            return {
                "success": True,
                "message": "缓存清除成功"
            }
        else:
            return {
                "success": False,
                "message": "缓存清除失败"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清除缓存失败: {str(e)}")

@data_router.get("/cache/status")
async def get_cache_status():
    """获取缓存状态信息"""
    try:
        # 获取所有缓存键
        keys = await redis_service.get_keys("api:*")
        
        return {
            "success": True,
            "cache_count": len(keys),
            "cache_keys": keys[:10],  # 只返回前10个键
            "message": f"当前共有 {len(keys)} 个缓存项"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取缓存状态失败: {str(e)}")

@data_router.delete("/cache/clear/{chart_id}")
async def clear_chart_cache(chart_id: int):
    """清除特定图表的缓存"""
    try:
        # 获取图表配置
        chart_config = await chart_service.get_chart(chart_id)
        if not chart_config:
            raise HTTPException(status_code=404, detail="图表不存在")
        
        # 生成图表相关的缓存键模式
        if hasattr(chart_config, 'dataset_id') and chart_config.dataset_id:
            # 从数据集获取数据源
            from services.dataset_service import dataset_service
            dataset = await dataset_service.get_dataset(chart_config.dataset_id)
            if dataset:
                from models.chart import DataSource
                data_source = DataSource(**dataset.data_source)
                cache_key = redis_service.generate_cache_key(
                    url=data_source.url,
                    method=data_source.method,
                    headers=data_source.headers
                )
                success = await redis_service.delete(cache_key)
            else:
                success = False
        else:
            # 从直接配置的数据源获取
            cache_key = redis_service.generate_cache_key(
                url=chart_config.data_source.url,
                method=chart_config.data_source.method,
                headers=chart_config.data_source.headers
            )
            success = await redis_service.delete(cache_key)
        
        if success:
            return {
                "success": True,
                "message": f"图表 {chart_id} 的缓存已清除"
            }
        else:
            return {
                "success": False,
                "message": f"图表 {chart_id} 的缓存清除失败或不存在"
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清除图表缓存失败: {str(e)}")
