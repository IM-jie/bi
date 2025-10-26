from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class DataSetConfig(BaseModel):
    """数据集配置模型"""
    id: Optional[int] = Field(None, description="数据集ID")
    name: str = Field(..., description="数据集名称")
    description: Optional[str] = Field(None, description="数据集描述")
    data_source: Dict[str, Any] = Field(..., description="数据源配置")
    fields_info: Optional[Dict[str, Any]] = Field(None, description="字段信息")
    sample_data: Optional[List[Dict[str, Any]]] = Field(None, description="示例数据")
    created_at: Optional[str] = Field(None, description="创建时间")
    updated_at: Optional[str] = Field(None, description="更新时间")
    is_active: Optional[bool] = Field(True, description="是否激活")

class DataSetCreate(BaseModel):
    """创建数据集请求模型"""
    name: str = Field(..., description="数据集名称")
    description: Optional[str] = Field(None, description="数据集描述")
    data_source: Dict[str, Any] = Field(..., description="数据源配置")

class DataSetUpdate(BaseModel):
    """更新数据集请求模型"""
    name: Optional[str] = Field(None, description="数据集名称")
    description: Optional[str] = Field(None, description="数据集描述")
    data_source: Optional[Dict[str, Any]] = Field(None, description="数据源配置")

class DataSetTestResponse(BaseModel):
    """数据集测试响应模型"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    fields: List[str] = Field(default_factory=list, description="字段列表")
    sample_data: List[Dict[str, Any]] = Field(default_factory=list, description="示例数据")
    data_count: int = Field(0, description="数据条数")
