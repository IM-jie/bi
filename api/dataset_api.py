from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from models.dataset import DataSetConfig, DataSetCreate, DataSetUpdate, DataSetTestResponse
from services.dataset_service import dataset_service
from utils.validators import ValidationError

dataset_router = APIRouter()

@dataset_router.post("/", response_model=DataSetConfig)
async def create_dataset(dataset_data: DataSetCreate):
    """创建数据集"""
    try:
        dataset = await dataset_service.create_dataset(dataset_data)
        return dataset
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"创建数据集失败: {str(e)}")

@dataset_router.get("/", response_model=List[DataSetConfig])
async def get_datasets(
    name: Optional[str] = Query(None, description="按名称搜索")
):
    """获取数据集列表"""
    try:
        datasets = await dataset_service.search_datasets(name=name)
        return datasets
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取数据集列表失败: {str(e)}")

@dataset_router.get("/{dataset_id}", response_model=DataSetConfig)
async def get_dataset(dataset_id: int):
    """获取单个数据集"""
    dataset = await dataset_service.get_dataset(dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="数据集不存在")
    return dataset

@dataset_router.put("/{dataset_id}", response_model=DataSetConfig)
async def update_dataset(dataset_id: int, dataset_data: DataSetUpdate):
    """更新数据集"""
    try:
        dataset = await dataset_service.update_dataset(dataset_id, dataset_data)
        if not dataset:
            raise HTTPException(status_code=404, detail="数据集不存在")
        return dataset
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"更新数据集失败: {str(e)}")

@dataset_router.delete("/{dataset_id}")
async def delete_dataset(dataset_id: int):
    """删除数据集"""
    success = await dataset_service.delete_dataset(dataset_id)
    if not success:
        raise HTTPException(status_code=404, detail="数据集不存在")
    return {"message": "数据集删除成功"}

@dataset_router.post("/{dataset_id}/test", response_model=DataSetTestResponse)
async def test_dataset(dataset_id: int):
    """测试数据集连接"""
    try:
        result = await dataset_service.test_dataset(dataset_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"测试数据集失败: {str(e)}")

@dataset_router.get("/{dataset_id}/fields")
async def get_dataset_fields(dataset_id: int):
    """获取数据集字段列表"""
    try:
        fields = await dataset_service.get_dataset_fields(dataset_id)
        return {"fields": fields}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取字段列表失败: {str(e)}")

@dataset_router.get("/{dataset_id}/preview")
async def preview_dataset(dataset_id: int):
    """预览数据集数据"""
    try:
        dataset = await dataset_service.get_dataset(dataset_id)
        if not dataset:
            raise HTTPException(status_code=404, detail="数据集不存在")
        
        return {
            "dataset_id": dataset.id,
            "name": dataset.name,
            "description": dataset.description,
            "data_source": dataset.data_source,
            "fields": dataset.fields_info.get("fields", []) if dataset.fields_info else [],
            "sample_data": dataset.sample_data or []
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"预览数据集失败: {str(e)}")
