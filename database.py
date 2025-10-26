from tortoise import Tortoise
from tortoise.models import Model
from tortoise import fields
from datetime import datetime
import os
from config import settings

# 数据库配置
DATABASE_URL = settings.DATABASE_URL

# Tortoise ORM配置
TORTOISE_ORM = {
    "connections": {
        "default": DATABASE_URL
    },
    "apps": {
        "models": {
            "models": ["database", "aerich.models"],
            "default_connection": "default",
        },
    },
}

class DataSet(Model):
    """数据集模型"""
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=255, description="数据集名称")
    description = fields.TextField(null=True, description="数据集描述")
    data_source = fields.JSONField(description="数据源配置")
    fields_info = fields.JSONField(null=True, description="字段信息")
    sample_data = fields.JSONField(null=True, description="示例数据")
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    updated_at = fields.DatetimeField(auto_now=True, description="更新时间")
    is_active = fields.BooleanField(default=True, description="是否激活")

    class Meta:
        table = "datasets"
        table_description = "数据集表"

class ChartConfig(Model):
    """图表配置模型"""
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=255, description="图表名称")
    description = fields.TextField(null=True, description="图表描述")
    chart_type = fields.CharField(max_length=50, description="图表类型")
    dataset_id = fields.IntField(null=True, description="数据集ID")
    data_source = fields.JSONField(null=True, description="数据源配置（兼容旧版本）")
    field_mapping = fields.JSONField(description="字段映射配置")
    chart_options = fields.JSONField(null=True, description="图表选项配置")
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    updated_at = fields.DatetimeField(auto_now=True, description="更新时间")
    is_active = fields.BooleanField(default=True, description="是否激活")

    class Meta:
        table = "chart_configs"
        table_description = "图表配置表"

async def init_db():
    """初始化数据库"""
    await Tortoise.init(config=TORTOISE_ORM)
    await Tortoise.generate_schemas()
    print("数据库初始化完成")

async def close_db():
    """关闭数据库连接"""
    await Tortoise.close_connections()
    print("数据库连接已关闭")
