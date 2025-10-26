from typing import List, Optional, Dict, Any
from models.dataset import DataSetConfig, DataSetCreate, DataSetUpdate, DataSetTestResponse
from utils.validators import DataValidator, ValidationError
from database import DataSet as DataSetDB
from services.data_service import data_service

class DataSetService:
    """数据集服务"""
    
    async def create_dataset(self, dataset_data: DataSetCreate) -> DataSetConfig:
        """创建数据集"""
        # 验证数据源配置
        errors = DataValidator.validate_data_source_config(dataset_data.data_source)
        if errors:
            raise ValidationError(f"数据源配置验证失败: {', '.join(errors)}")
        
        # 测试数据源连接
        test_result = await self._test_data_source(dataset_data.data_source)
        if not test_result.success:
            raise ValidationError(f"数据源连接失败: {test_result.message}")
        
        # 创建数据集记录
        dataset_db = await DataSetDB.create(
            name=dataset_data.name,
            description=dataset_data.description,
            data_source=dataset_data.data_source,
            fields_info={"fields": test_result.fields},
            sample_data=test_result.sample_data[:5] if test_result.sample_data else []
        )
        
        # 转换为Pydantic模型
        return self._db_to_pydantic(dataset_db)
    
    async def get_dataset(self, dataset_id: int) -> Optional[DataSetConfig]:
        """获取单个数据集"""
        dataset_db = await DataSetDB.get_or_none(id=dataset_id, is_active=True)
        if not dataset_db:
            return None
        
        return self._db_to_pydantic(dataset_db)
    
    async def get_all_datasets(self) -> List[DataSetConfig]:
        """获取所有数据集"""
        datasets_db = await DataSetDB.filter(is_active=True).all()
        return [self._db_to_pydantic(dataset) for dataset in datasets_db]
    
    async def update_dataset(self, dataset_id: int, dataset_data: DataSetUpdate) -> Optional[DataSetConfig]:
        """更新数据集"""
        dataset_db = await DataSetDB.get_or_none(id=dataset_id, is_active=True)
        if not dataset_db:
            return None
        
        update_data = dataset_data.dict(exclude_unset=True)
        
        # 如果更新了数据源，需要重新测试
        if "data_source" in update_data:
            errors = DataValidator.validate_data_source_config(update_data["data_source"])
            if errors:
                raise ValidationError(f"数据源配置验证失败: {', '.join(errors)}")
            
            test_result = await self._test_data_source(update_data["data_source"])
            if not test_result.success:
                raise ValidationError(f"数据源连接失败: {test_result.message}")
            
            # 更新字段信息和示例数据
            update_data["fields_info"] = {"fields": test_result.fields}
            update_data["sample_data"] = test_result.sample_data[:5] if test_result.sample_data else []
        
        # 更新字段
        for field, value in update_data.items():
            setattr(dataset_db, field, value)
        
        await dataset_db.save()
        return self._db_to_pydantic(dataset_db)
    
    async def delete_dataset(self, dataset_id: int) -> bool:
        """删除数据集（软删除）"""
        dataset_db = await DataSetDB.get_or_none(id=dataset_id, is_active=True)
        if not dataset_db:
            return False
        
        dataset_db.is_active = False
        await dataset_db.save()
        return True
    
    async def test_dataset(self, dataset_id: int) -> DataSetTestResponse:
        """测试数据集连接"""
        dataset_db = await DataSetDB.get_or_none(id=dataset_id, is_active=True)
        if not dataset_db:
            return DataSetTestResponse(
                success=False,
                message="数据集不存在",
                fields=[],
                sample_data=[],
                data_count=0
            )
        
        test_result = await self._test_data_source(dataset_db.data_source)
        
        # 更新数据集信息
        if test_result.success:
            dataset_db.fields_info = {"fields": test_result.fields}
            dataset_db.sample_data = test_result.sample_data[:5] if test_result.sample_data else []
            await dataset_db.save()
        
        return test_result
    
    async def get_dataset_fields(self, dataset_id: int) -> List[str]:
        """获取数据集字段列表"""
        dataset_db = await DataSetDB.get_or_none(id=dataset_id, is_active=True)
        if not dataset_db:
            return []
        
        if dataset_db.fields_info and "fields" in dataset_db.fields_info:
            return dataset_db.fields_info["fields"]
        
        # 如果没有字段信息，重新测试数据源
        test_result = await self._test_data_source(dataset_db.data_source)
        if test_result.success:
            dataset_db.fields_info = {"fields": test_result.fields}
            await dataset_db.save()
            return test_result.fields
        
        return []
    
    async def search_datasets(self, name: Optional[str] = None) -> List[DataSetConfig]:
        """搜索数据集"""
        query = DataSetDB.filter(is_active=True)
        
        if name:
            query = query.filter(name__icontains=name)
        
        datasets_db = await query.all()
        return [self._db_to_pydantic(dataset) for dataset in datasets_db]
    
    async def _test_data_source(self, data_source: Dict[str, Any]) -> DataSetTestResponse:
        """测试数据源连接"""
        try:
            from models.chart import DataSource
            data_source_obj = DataSource(**data_source)
            
            # 获取原始数据
            raw_data = await data_service.fetch_data(data_source_obj)
            
            if not raw_data:
                return DataSetTestResponse(
                    success=True,
                    message="数据源连接成功，但无数据",
                    fields=[],
                    sample_data=[],
                    data_count=0
                )
            
            # 提取字段
            fields = set()
            for item in raw_data:
                if isinstance(item, dict):
                    fields.update(item.keys())
            
            return DataSetTestResponse(
                success=True,
                message=f"数据源连接成功，获取到 {len(raw_data)} 条数据",
                fields=sorted(list(fields)),
                sample_data=raw_data[:3],
                data_count=len(raw_data)
            )
            
        except Exception as e:
            return DataSetTestResponse(
                success=False,
                message=f"数据源连接失败: {str(e)}",
                fields=[],
                sample_data=[],
                data_count=0
            )
    
    def _db_to_pydantic(self, dataset_db: DataSetDB) -> DataSetConfig:
        """将数据库模型转换为Pydantic模型"""
        return DataSetConfig(
            id=dataset_db.id,
            name=dataset_db.name,
            description=dataset_db.description,
            data_source=dataset_db.data_source,
            fields_info=dataset_db.fields_info,
            sample_data=dataset_db.sample_data,
            created_at=dataset_db.created_at.isoformat(),
            updated_at=dataset_db.updated_at.isoformat(),
            is_active=dataset_db.is_active
        )

# 创建全局服务实例
dataset_service = DataSetService()
