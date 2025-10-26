from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum

class ChartType(str, Enum):
    """图表类型枚举"""
    LINE = "line"          # 折线图
    BAR = "bar"            # 柱状图
    PIE = "pie"            # 饼图
    TABLE = "table"        # 表格

class StringOperation(BaseModel):
    """字符串操作配置"""
    operation: str = Field(..., description="操作类型: substring, replace, trim, upper, lower")
    start: Optional[int] = Field(None, description="截取开始位置")
    length: Optional[int] = Field(None, description="截取长度")
    old_str: Optional[str] = Field(None, description="要替换的字符串")
    new_str: Optional[str] = Field(None, description="替换后的字符串")

class FieldOperation(BaseModel):
    """字段操作配置"""
    field: str = Field(..., description="字段名")
    string_operation: Optional[StringOperation] = Field(None, description="字符串操作")

class MetricConfig(BaseModel):
    """指标配置"""
    field: str = Field(..., description="字段名")
    calculation: str = Field(..., description="计算方式: count, sum, avg, max, min, distinct_count")
    alias: Optional[str] = Field(None, description="指标别名")

class DerivedMetric(BaseModel):
    """衍生指标配置"""
    name: str = Field(..., description="衍生指标名称")
    formula: str = Field(..., description="计算公式，支持 +, -, *, / 操作")
    fields: List[str] = Field(..., description="参与计算的字段列表")

class TableConfig(BaseModel):
    """表格配置"""
    table_type: str = Field(..., description="表格类型: view, aggregate")
    dimensions: Optional[List[str]] = Field(None, description="聚合维度字段")
    metrics: Optional[List[MetricConfig]] = Field(None, description="聚合指标配置")
    page_size: Optional[int] = Field(20, description="分页大小")

class FieldMapping(BaseModel):
    """字段映射配置"""
    x_axis: Optional[str] = Field(None, description="X轴字段名")
    y_axis: Optional[str] = Field(None, description="Y轴字段名")
    dimensions: Optional[List[str]] = Field(default_factory=list, description="维度字段列表")
    metrics: Optional[List[str]] = Field(default_factory=list, description="指标字段列表")
    group_by: Optional[str] = Field(None, description="分组字段")
    color_by: Optional[str] = Field(None, description="颜色分组字段")
    
    # 新增字段操作配置
    x_axis_operation: Optional[FieldOperation] = Field(None, description="X轴字段操作")
    dimension_operations: Optional[List[FieldOperation]] = Field(default_factory=list, description="维度字段操作列表")
    
    # 指标配置
    metric_configs: Optional[List[MetricConfig]] = Field(default_factory=list, description="指标配置列表")
    derived_metrics: Optional[List[DerivedMetric]] = Field(default_factory=list, description="衍生指标配置")
    
    # 表格配置
    table_config: Optional[TableConfig] = Field(None, description="表格配置")

class DataSource(BaseModel):
    """数据源配置"""
    url: str = Field(..., description="数据接口URL")
    method: str = Field(default="GET", description="请求方法")
    headers: Optional[Dict[str, str]] = Field(default_factory=dict, description="请求头")
    params: Optional[Dict[str, Any]] = Field(default_factory=dict, description="请求参数")
    body: Optional[Dict[str, Any]] = Field(None, description="请求体")
    data_path: Optional[str] = Field(None, description="数据在响应中的路径，如 'data.items'")

class ChartConfig(BaseModel):
    """图表配置模型"""
    id: Optional[str] = Field(None, description="图表ID")
    name: str = Field(..., description="图表名称")
    description: Optional[str] = Field(None, description="图表描述")
    chart_type: ChartType = Field(..., description="图表类型")
    dataset_id: Optional[int] = Field(None, description="数据集ID")
    data_source: Optional[DataSource] = Field(None, description="数据源配置")
    field_mapping: FieldMapping = Field(..., description="字段映射配置")
    chart_options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="图表选项配置")
    created_at: Optional[str] = Field(None, description="创建时间")
    updated_at: Optional[str] = Field(None, description="更新时间")

class ChartConfigCreate(BaseModel):
    """创建图表配置请求模型"""
    name: str = Field(..., description="图表名称")
    description: Optional[str] = Field(None, description="图表描述")
    chart_type: ChartType = Field(..., description="图表类型")
    dataset_id: Optional[int] = Field(None, description="数据集ID")
    data_source: Optional[DataSource] = Field(None, description="数据源配置（兼容旧版本）")
    field_mapping: FieldMapping = Field(..., description="字段映射配置")
    chart_options: Optional[Dict[str, Any]] = Field(default_factory=dict, description="图表选项配置")

class ChartConfigUpdate(BaseModel):
    """更新图表配置请求模型"""
    name: Optional[str] = Field(None, description="图表名称")
    description: Optional[str] = Field(None, description="图表描述")
    chart_type: Optional[ChartType] = Field(None, description="图表类型")
    dataset_id: Optional[int] = Field(None, description="数据集ID")
    data_source: Optional[DataSource] = Field(None, description="数据源配置（兼容旧版本）")
    field_mapping: Optional[FieldMapping] = Field(None, description="字段映射配置")
    chart_options: Optional[Dict[str, Any]] = Field(None, description="图表选项配置")

class EChartsOption(BaseModel):
    """ECharts配置选项"""
    title: Optional[Dict[str, Any]] = Field(None, description="标题配置")
    tooltip: Optional[Dict[str, Any]] = Field(None, description="提示框配置")
    legend: Optional[Dict[str, Any]] = Field(None, description="图例配置")
    grid: Optional[Dict[str, Any]] = Field(None, description="网格配置")
    xAxis: Optional[Dict[str, Any]] = Field(None, description="X轴配置")
    yAxis: Optional[Dict[str, Any]] = Field(None, description="Y轴配置")
    series: List[Dict[str, Any]] = Field(default_factory=list, description="系列配置")
    dataset: Optional[Dict[str, Any]] = Field(None, description="数据集配置")

class ChartDataResponse(BaseModel):
    """图表数据响应模型"""
    chart_id: int = Field(..., description="图表ID")
    chart_type: ChartType = Field(..., description="图表类型")
    data: List[Dict[str, Any]] = Field(..., description="图表数据")
    config: ChartConfig = Field(..., description="图表配置")
    echarts_option: Optional[EChartsOption] = Field(None, description="ECharts配置")
