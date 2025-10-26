from typing import List, Optional, Dict, Any
import json
from datetime import datetime
from models.chart import ChartConfig, ChartConfigCreate, ChartConfigUpdate
from utils.validators import DataValidator, ValidationError
from database import ChartConfig as ChartConfigDB, DataSet as DataSetDB
from services.dataset_service import dataset_service

class ChartService:
    """图表配置服务"""
    
    async def create_chart(self, chart_data: ChartConfigCreate) -> ChartConfig:
        """创建图表配置"""
        # 验证数据
        config_dict = chart_data.dict()
        errors = DataValidator.validate_chart_config(config_dict)
        if errors:
            raise ValidationError(f"图表配置验证失败: {', '.join(errors)}")
        
        # 处理数据源
        data_source_dict = None
        if chart_data.dataset_id:
            # 使用数据集
            dataset = await dataset_service.get_dataset(chart_data.dataset_id)
            if not dataset:
                raise ValidationError("指定的数据集不存在")
            data_source_dict = dataset.data_source
        elif chart_data.data_source:
            # 使用直接配置的数据源
            data_source_dict = chart_data.data_source.dict()
        else:
            raise ValidationError("必须指定数据集ID或数据源配置")
        
        # 创建数据库记录
        chart_db = await ChartConfigDB.create(
            name=chart_data.name,
            description=chart_data.description,
            chart_type=chart_data.chart_type,
            dataset_id=chart_data.dataset_id,
            data_source=data_source_dict,
            field_mapping=chart_data.field_mapping.dict(),
            chart_options=chart_data.chart_options or {}
        )
        
        # 处理数据源信息
        from models.chart import DataSource
        if chart_data.dataset_id:
            # 使用数据集时，从数据集获取数据源信息
            dataset = await dataset_service.get_dataset(chart_data.dataset_id)
            data_source_obj = DataSource(**dataset.data_source) if dataset else None
        else:
            # 使用直接配置的数据源
            data_source_obj = chart_data.data_source
        
        # 转换为Pydantic模型
        return ChartConfig(
            id=str(chart_db.id),
            name=chart_db.name,
            description=chart_db.description,
            chart_type=chart_db.chart_type,
            dataset_id=chart_db.dataset_id,
            data_source=data_source_obj,
            field_mapping=chart_data.field_mapping,
            chart_options=chart_db.chart_options,
            created_at=chart_db.created_at.isoformat(),
            updated_at=chart_db.updated_at.isoformat()
        )
    
    async def get_chart(self, chart_id: int) -> Optional[ChartConfig]:
        """获取单个图表配置"""
        chart_db = await ChartConfigDB.get_or_none(id=chart_id, is_active=True)
        if not chart_db:
            return None
        
        return self._db_to_pydantic(chart_db)
    
    async def get_all_charts(self) -> List[ChartConfig]:
        """获取所有图表配置"""
        charts_db = await ChartConfigDB.filter(is_active=True).all()
        return [self._db_to_pydantic(chart) for chart in charts_db]
    
    async def update_chart(self, chart_id: int, chart_data: ChartConfigUpdate) -> Optional[ChartConfig]:
        """更新图表配置"""
        chart_db = await ChartConfigDB.get_or_none(id=chart_id, is_active=True)
        if not chart_db:
            return None
        
        update_data = chart_data.dict(exclude_unset=True)
        
        # 更新字段
        for field, value in update_data.items():
            if field == "data_source":
                chart_db.data_source = value.dict() if hasattr(value, 'dict') else value
            elif field == "field_mapping":
                chart_db.field_mapping = value.dict() if hasattr(value, 'dict') else value
            else:
                setattr(chart_db, field, value)
        
        await chart_db.save()
        return self._db_to_pydantic(chart_db)
    
    async def delete_chart(self, chart_id: int) -> bool:
        """删除图表配置（软删除）"""
        chart_db = await ChartConfigDB.get_or_none(id=chart_id, is_active=True)
        if not chart_db:
            return False
        
        chart_db.is_active = False
        await chart_db.save()
        return True
    
    async def search_charts(self, name: Optional[str] = None, chart_type: Optional[str] = None) -> List[ChartConfig]:
        """搜索图表配置"""
        query = ChartConfigDB.filter(is_active=True)
        
        if name:
            query = query.filter(name__icontains=name)
        
        if chart_type:
            query = query.filter(chart_type=chart_type)
        
        charts_db = await query.all()
        return [self._db_to_pydantic(chart) for chart in charts_db]
    
    def _db_to_pydantic(self, chart_db: ChartConfigDB) -> ChartConfig:
        """将数据库模型转换为Pydantic模型"""
        from models.chart import DataSource, FieldMapping
        
        # 处理数据源
        data_source_obj = None
        if chart_db.data_source:
            data_source_obj = DataSource(**chart_db.data_source)
        elif chart_db.dataset_id:
            # 如果使用数据集但没有存储数据源，需要从数据集获取
            # 这里暂时返回None，实际使用时会在数据服务中处理
            data_source_obj = None
        
        return ChartConfig(
            id=str(chart_db.id),
            name=chart_db.name,
            description=chart_db.description,
            chart_type=chart_db.chart_type,
            dataset_id=chart_db.dataset_id,
            data_source=data_source_obj,
            field_mapping=FieldMapping(**chart_db.field_mapping),
            chart_options=chart_db.chart_options or {},
            created_at=chart_db.created_at.isoformat(),
            updated_at=chart_db.updated_at.isoformat()
        )

# 创建全局服务实例
chart_service = ChartService()
