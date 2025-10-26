import httpx
import json
import re
from typing import Dict, Any, List, Optional
from models.chart import ChartConfig, ChartDataResponse, ChartType, EChartsOption, StringOperation, FieldOperation, MetricConfig, DerivedMetric, TableConfig
import pandas as pd
import numpy as np
from services.redis_service import redis_service
from config import settings

class DataService:
    """数据获取和处理服务"""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def fetch_data(self, data_source) -> List[Dict[str, Any]]:
        """从外部接口获取数据（支持Redis缓存）"""
        try:
            # 生成缓存键
            cache_key = redis_service.generate_cache_key(
                url=data_source.url,
                method=data_source.method,
                headers=data_source.headers
            )
            
            # 尝试从Redis获取缓存数据
            cached_data = await redis_service.get(cache_key)
            if cached_data is not None:
                print(f"✅ 从Redis缓存获取数据: {cache_key}")
                return cached_data
            
            print(f"📡 从API获取数据: {data_source.url}")
            
            # 构建请求参数
            request_kwargs = {
                "method": data_source.method,
                "url": data_source.url,
                "headers": data_source.headers or {},
                "params": data_source.params or {}
            }
            
            if data_source.body and data_source.method.upper() in ["POST", "PUT", "PATCH"]:
                request_kwargs["json"] = data_source.body
            
            # 发送请求
            response = await self.client.request(**request_kwargs)
            response.raise_for_status()
            
            data = response.json()
            
            # 如果指定了数据路径，则提取对应路径的数据
            if data_source.data_path:
                data = self._extract_data_by_path(data, data_source.data_path)
            
            # 确保返回的是列表格式
            if isinstance(data, dict):
                data = [data]
            elif not isinstance(data, list):
                data = []
            
            # 将数据存储到Redis缓存
            cache_success = await redis_service.set(
                cache_key, 
                data, 
                expire_time=settings.REDIS_CACHE_EXPIRE
            )
            if cache_success:
                print(f"✅ 数据已缓存到Redis: {cache_key}")
            else:
                print(f"⚠️  数据缓存失败，但API调用成功")
            
            return data
            
        except Exception as e:
            raise Exception(f"数据获取失败: {str(e)}")
    
    def _extract_data_by_path(self, data: Any, path: str) -> Any:
        """根据路径提取数据"""
        keys = path.split('.')
        for key in keys:
            if isinstance(data, dict) and key in data:
                data = data[key]
            else:
                return []
        return data
    
    def process_chart_data(self, raw_data: List[Dict[str, Any]], chart_config: ChartConfig) -> List[Dict[str, Any]]:
        """处理图表数据"""
        if not raw_data:
            return []
        
        # 使用pandas处理数据
        df = pd.DataFrame(raw_data)
        
        # 根据字段映射处理数据
        field_mapping = chart_config.field_mapping
        
        # 处理字符串操作
        df = self._apply_string_operations(df, field_mapping)
        
        # 处理指标计算
        df = self._apply_metric_calculations(df, field_mapping)
        
        # 处理衍生指标
        df = self._apply_derived_metrics(df, field_mapping)
        
        # 根据图表类型处理数据
        if chart_config.chart_type == ChartType.TABLE:
            return self._process_table_data(df, field_mapping)
        else:
            return self._process_chart_data(df, field_mapping, chart_config.chart_type)
    
    def _apply_string_operations(self, df: pd.DataFrame, field_mapping) -> pd.DataFrame:
        """应用字符串操作"""
        # 处理X轴字段操作
        if field_mapping.x_axis_operation:
            df = self._apply_field_operation(df, field_mapping.x_axis_operation)
        
        # 处理维度字段操作
        if field_mapping.dimension_operations:
            for operation in field_mapping.dimension_operations:
                df = self._apply_field_operation(df, operation)
        
        return df
    
    def _apply_field_operation(self, df: pd.DataFrame, operation: FieldOperation) -> pd.DataFrame:
        """应用字段操作"""
        if operation.field not in df.columns:
            return df
        
        if not operation.string_operation:
            return df
        
        str_op = operation.string_operation
        field = operation.field
        
        if str_op.operation == "substring":
            if str_op.start is not None and str_op.length is not None:
                df[field] = df[field].astype(str).str.slice(str_op.start, str_op.start + str_op.length)
        elif str_op.operation == "replace":
            if str_op.old_str and str_op.new_str is not None:
                df[field] = df[field].astype(str).str.replace(str_op.old_str, str_op.new_str)
        elif str_op.operation == "trim":
            df[field] = df[field].astype(str).str.strip()
        elif str_op.operation == "upper":
            df[field] = df[field].astype(str).str.upper()
        elif str_op.operation == "lower":
            df[field] = df[field].astype(str).str.lower()
        
        return df
    
    def _apply_metric_calculations(self, df: pd.DataFrame, field_mapping) -> pd.DataFrame:
        """应用指标计算"""
        if not field_mapping.metric_configs:
            return df
        
        for metric_config in field_mapping.metric_configs:
            field = metric_config.field
            if field not in df.columns:
                continue
            
            # 确保字段为数值类型
            df[field] = pd.to_numeric(df[field], errors='coerce')
            
            alias = metric_config.alias or f"{field}_{metric_config.calculation}"
            
            if metric_config.calculation == "count":
                df[alias] = 1  # 计数，后续聚合时使用
            elif metric_config.calculation == "sum":
                df[alias] = df[field]
            elif metric_config.calculation == "avg":
                df[alias] = df[field]
            elif metric_config.calculation == "max":
                df[alias] = df[field]
            elif metric_config.calculation == "min":
                df[alias] = df[field]
            elif metric_config.calculation == "distinct_count":
                df[alias] = df[field]
        
        return df
    
    def _apply_derived_metrics(self, df: pd.DataFrame, field_mapping) -> pd.DataFrame:
        """应用衍生指标计算"""
        if not field_mapping.derived_metrics:
            return df
        
        for derived_metric in field_mapping.derived_metrics:
            try:
                # 确保所有参与计算的字段都是数值类型
                for field in derived_metric.fields:
                    if field in df.columns:
                        df[field] = pd.to_numeric(df[field], errors='coerce')
                
                # 解析公式并计算
                formula = derived_metric.formula
                for field in derived_metric.fields:
                    if field in df.columns:
                        formula = formula.replace(field, f"df['{field}']")
                
                # 安全地执行公式计算
                df[derived_metric.name] = eval(formula)
            except Exception as e:
                print(f"计算衍生指标 {derived_metric.name} 失败: {e}")
                df[derived_metric.name] = 0
        
        return df
    
    def _process_chart_data(self, df: pd.DataFrame, field_mapping, chart_type: str) -> List[Dict[str, Any]]:
        """处理图表数据"""
        # 如果配置了维度，需要进行分组聚合
        if field_mapping.dimensions and len(field_mapping.dimensions) > 0:
            return self._process_grouped_data(df, field_mapping, chart_type)
        
        # 否则返回原始数据格式
        processed_data = []
        
        for _, row in df.iterrows():
            item = {}
            
            # 处理X轴数据
            if field_mapping.x_axis and field_mapping.x_axis in df.columns:
                item['x'] = row[field_mapping.x_axis]
            
            # 处理Y轴数据
            if field_mapping.y_axis and field_mapping.y_axis in df.columns:
                item['y'] = row[field_mapping.y_axis]
            
            # 处理维度数据
            if field_mapping.dimensions:
                for dim in field_mapping.dimensions:
                    if dim in df.columns:
                        item[dim] = row[dim]
            
            # 处理指标数据
            if field_mapping.metrics:
                for metric in field_mapping.metrics:
                    if metric in df.columns:
                        item[metric] = row[metric]
            
            # 处理指标配置数据
            if field_mapping.metric_configs:
                for metric_config in field_mapping.metric_configs:
                    alias = metric_config.alias or f"{metric_config.field}_{metric_config.calculation}"
                    if alias in df.columns:
                        item[alias] = row[alias]
            
            # 处理衍生指标数据
            if field_mapping.derived_metrics:
                for derived_metric in field_mapping.derived_metrics:
                    if derived_metric.name in df.columns:
                        item[derived_metric.name] = row[derived_metric.name]
            
            # 处理分组数据
            if field_mapping.group_by and field_mapping.group_by in df.columns:
                item['group'] = row[field_mapping.group_by]
            
            # 处理颜色分组数据
            if field_mapping.color_by and field_mapping.color_by in df.columns:
                item['color'] = row[field_mapping.color_by]
            
            # 保留原始数据
            item.update(row.to_dict())
            
            processed_data.append(item)
        
        return processed_data
    
    def _process_grouped_data(self, df: pd.DataFrame, field_mapping, chart_type: str) -> List[Dict[str, Any]]:
        """处理分组数据（按维度分组）"""
        if not field_mapping.x_axis or field_mapping.x_axis not in df.columns:
            return df.to_dict('records')
        
        # 确定分组的维度和指标
        dimension_fields = field_mapping.dimensions or []
        metric_fields = []
        
        if field_mapping.y_axis and field_mapping.y_axis in df.columns:
            metric_fields.append(field_mapping.y_axis)
        
        if field_mapping.metrics:
            metric_fields.extend(field_mapping.metrics)
        
        # 如果没有指标字段，直接返回
        if not metric_fields:
            return df.to_dict('records')
        
        # 如果没有维度，直接按X轴分组并聚合
        if not dimension_fields:
            group_by_fields = [field_mapping.x_axis]
            grouped = df.groupby(group_by_fields)
            
            # 聚合所有指标字段
            agg_dict = {}
            for metric in metric_fields:
                if metric in df.columns:
                    agg_dict[metric] = 'sum'
            
            if agg_dict:
                result = grouped[list(agg_dict.keys())].agg(agg_dict).reset_index()
                return result.to_dict('records')
            else:
                return df.to_dict('records')
        
        # 有维度的情况：按X轴和维度分组，每个维度一个系列
        group_by_fields = [field_mapping.x_axis] + dimension_fields
        grouped = df.groupby(group_by_fields)
        
        # 聚合所有指标字段
        agg_dict = {}
        for metric in metric_fields:
            if metric in df.columns:
                agg_dict[metric] = 'sum'
        
        if agg_dict:
            result = grouped[list(agg_dict.keys())].agg(agg_dict).reset_index()
            
            # 构造系列数据结构
            series_data = []
            for _, row in result.iterrows():
                item = {
                    'x': row[field_mapping.x_axis],
                    'value': {}
                }
                
                # 添加维度信息
                for dim in dimension_fields:
                    if dim in row.index:
                        item[dim] = row[dim]
                        item['value'][dim] = row[dim]
                
                # 添加指标值
                for metric in metric_fields:
                    if metric in row.index:
                        item['value'][metric] = row[metric]
                
                # 保留完整的行数据
                item.update(row.to_dict())
                
                series_data.append(item)
            
            return series_data
        else:
            return df.to_dict('records')
    
    def _process_table_data(self, df: pd.DataFrame, field_mapping) -> List[Dict[str, Any]]:
        """处理表格数据"""
        if not field_mapping.table_config:
            return df.to_dict('records')
        
        table_config = field_mapping.table_config
        
        if table_config.table_type == "view":
            # 视图表格：直接返回数据
            return df.to_dict('records')
        elif table_config.table_type == "aggregate":
            # 聚合表格：根据维度和指标进行聚合
            return self._create_aggregate_table(df, table_config)
        
        return df.to_dict('records')
    
    def _create_aggregate_table(self, df: pd.DataFrame, table_config: TableConfig) -> List[Dict[str, Any]]:
        """创建聚合表格"""
        if not table_config.dimensions or not table_config.metrics:
            return df.to_dict('records')
        
        # 按维度分组
        groupby_cols = table_config.dimensions
        grouped = df.groupby(groupby_cols)
        
        result = []
        
        for name, group in grouped:
            row = {}
            
            # 添加维度数据
            if len(groupby_cols) == 1:
                row[groupby_cols[0]] = name
            else:
                for i, col in enumerate(groupby_cols):
                    row[col] = name[i] if isinstance(name, tuple) else name
            
            # 添加聚合指标数据
            for metric_config in table_config.metrics:
                field = metric_config.field
                alias = metric_config.alias or f"{field}_{metric_config.calculation}"
                
                if field in group.columns:
                    if metric_config.calculation == "count":
                        row[alias] = len(group)
                    elif metric_config.calculation == "sum":
                        row[alias] = group[field].sum()
                    elif metric_config.calculation == "avg":
                        row[alias] = group[field].mean()
                    elif metric_config.calculation == "max":
                        row[alias] = group[field].max()
                    elif metric_config.calculation == "min":
                        row[alias] = group[field].min()
                    elif metric_config.calculation == "distinct_count":
                        row[alias] = group[field].nunique()
            
            result.append(row)
        
        return result
    
    def generate_echarts_config(self, chart_config: ChartConfig, processed_data: List[Dict[str, Any]]) -> EChartsOption:
        """生成ECharts配置"""
        if not processed_data:
            return EChartsOption()
        
        df = pd.DataFrame(processed_data)
        field_mapping = chart_config.field_mapping
        
        # 基础配置
        option = {
            "title": {
                "text": chart_config.name,
                "left": "center"
            },
            "tooltip": {
                "trigger": "axis" if chart_config.chart_type in [ChartType.LINE, ChartType.BAR] else "item"
            },
            "legend": {
                "top": "bottom"
            }
        }
        
        # 根据图表类型生成不同的配置
        if chart_config.chart_type == ChartType.LINE:
            option.update(self._generate_line_chart(df, field_mapping))
        elif chart_config.chart_type == ChartType.BAR:
            option.update(self._generate_bar_chart(df, field_mapping))
        elif chart_config.chart_type == ChartType.PIE:
            option.update(self._generate_pie_chart(df, field_mapping))
        elif chart_config.chart_type == ChartType.TABLE:
            option.update(self._generate_table_chart(df, field_mapping))
        
        # 应用自定义选项
        if chart_config.chart_options:
            option.update(chart_config.chart_options)
        
        return EChartsOption(**option)
    
    def _generate_line_chart(self, df: pd.DataFrame, field_mapping) -> Dict[str, Any]:
        """生成折线图配置"""
        x_data = sorted(df[field_mapping.x_axis].unique().tolist()) if field_mapping.x_axis else []
        
        # 检查是否有维度字段
        dimension_fields = field_mapping.dimensions or []
        
        series_data = []
        
        # 如果有维度字段，按维度分组生成多条线
        if dimension_fields:
            for dim in dimension_fields:
                if dim in df.columns:
                    # 获取该维度的所有唯一值
                    dim_values = df[dim].unique().tolist()
                    
                    for dim_value in dim_values:
                        # 筛选该维度的数据
                        dim_df = df[df[dim] == dim_value]
                        
                        # 按X轴分组并聚合Y轴数据
                        if field_mapping.y_axis and field_mapping.y_axis in df.columns:
                            grouped = dim_df.groupby(field_mapping.x_axis)
                            y_aggregated = grouped[field_mapping.y_axis].sum().reset_index()
                            
                            # 构造数据点
                            data_points = []
                            for x_val in x_data:
                                row = y_aggregated[y_aggregated[field_mapping.x_axis] == x_val]
                                if len(row) > 0:
                                    data_points.append(row[field_mapping.y_axis].iloc[0])
                                else:
                                    data_points.append(0)
                            
                            series_data.append({
                                "name": f"{dim}:{dim_value}",
                                "type": "line",
                                "data": data_points
                            })
        else:
            # 没有维度，直接使用Y轴数据
            # 按X轴分组并聚合
            if field_mapping.y_axis and field_mapping.y_axis in df.columns:
                grouped = df.groupby(field_mapping.x_axis)
                y_aggregated = grouped[field_mapping.y_axis].sum().reset_index()
                
                y_data = []
                for x_val in x_data:
                    row = y_aggregated[y_aggregated[field_mapping.x_axis] == x_val]
                    if len(row) > 0:
                        y_data.append(row[field_mapping.y_axis].iloc[0])
                    else:
                        y_data.append(0)
                
                series_data.append({
                    "name": field_mapping.y_axis or "数据",
                    "type": "line",
                    "data": y_data
                })
        
        return {
            "xAxis": {
                "type": "category",
                "data": x_data
            },
            "yAxis": {
                "type": "value"
            },
            "series": series_data
        }
    
    def _generate_bar_chart(self, df: pd.DataFrame, field_mapping) -> Dict[str, Any]:
        """生成柱状图配置"""
        x_data = sorted(df[field_mapping.x_axis].unique().tolist()) if field_mapping.x_axis else []
        
        # 检查是否有维度字段
        dimension_fields = field_mapping.dimensions or []
        
        series_data = []
        
        # 如果有维度字段，按维度分组生成多个柱子
        if dimension_fields:
            for dim in dimension_fields:
                if dim in df.columns:
                    # 获取该维度的所有唯一值
                    dim_values = df[dim].unique().tolist()
                    
                    for dim_value in dim_values:
                        # 筛选该维度的数据
                        dim_df = df[df[dim] == dim_value]
                        
                        # 按X轴分组并聚合Y轴数据
                        if field_mapping.y_axis and field_mapping.y_axis in df.columns:
                            grouped = dim_df.groupby(field_mapping.x_axis)
                            y_aggregated = grouped[field_mapping.y_axis].sum().reset_index()
                            
                            # 构造数据点
                            data_points = []
                            for x_val in x_data:
                                row = y_aggregated[y_aggregated[field_mapping.x_axis] == x_val]
                                if len(row) > 0:
                                    data_points.append(row[field_mapping.y_axis].iloc[0])
                                else:
                                    data_points.append(0)
                            
                            series_data.append({
                                "name": f"{dim}:{dim_value}",
                                "type": "bar",
                                "data": data_points
                            })
        else:
            # 没有维度，直接使用Y轴数据
            # 按X轴分组并聚合
            if field_mapping.y_axis and field_mapping.y_axis in df.columns:
                grouped = df.groupby(field_mapping.x_axis)
                y_aggregated = grouped[field_mapping.y_axis].sum().reset_index()
                
                y_data = []
                for x_val in x_data:
                    row = y_aggregated[y_aggregated[field_mapping.x_axis] == x_val]
                    if len(row) > 0:
                        y_data.append(row[field_mapping.y_axis].iloc[0])
                    else:
                        y_data.append(0)
                
                series_data.append({
                    "name": field_mapping.y_axis or "数据",
                    "type": "bar",
                    "data": y_data
                })
        
        return {
            "xAxis": {
                "type": "category",
                "data": x_data
            },
            "yAxis": {
                "type": "value"
            },
            "series": series_data
        }
    
    def _generate_pie_chart(self, df: pd.DataFrame, field_mapping) -> Dict[str, Any]:
        """生成饼图配置"""
        if not field_mapping.x_axis or not field_mapping.y_axis:
            return {"series": []}
        
        pie_data = []
        for _, row in df.iterrows():
            pie_data.append({
                "name": str(row[field_mapping.x_axis]),
                "value": float(row[field_mapping.y_axis]) if pd.notna(row[field_mapping.y_axis]) else 0
            })
        
        return {
            "series": [{
                "name": field_mapping.x_axis,
                "type": "pie",
                "radius": "50%",
                "data": pie_data,
                "emphasis": {
                    "itemStyle": {
                        "shadowBlur": 10,
                        "shadowOffsetX": 0,
                        "shadowColor": "rgba(0, 0, 0, 0.5)"
                    }
                }
            }]
        }
    
    def _generate_table_chart(self, df: pd.DataFrame, field_mapping) -> Dict[str, Any]:
        """生成表格配置"""
        if not field_mapping.table_config:
            # 默认表格配置：显示所有列的前20行
            columns = [{"text": col} for col in df.columns]
            rows = []
            for _, row in df.head(20).iterrows():
                rows.append([str(val) for val in row.values])
            
            return {
                "series": [{
                    "type": "table",
                    "data": rows,
                    "columns": columns
                }]
            }
        
        table_config = field_mapping.table_config
        
        if table_config.table_type == "view":
            # 视图表格：直接显示所有列
            columns = [{"text": col} for col in df.columns]
            rows = []
            page_size = table_config.page_size or 20
            
            for _, row in df.head(page_size).iterrows():
                rows.append([str(val) for val in row.values])
            
            return {
                "series": [{
                    "type": "table",
                    "data": rows,
                    "columns": columns,
                    "pageSize": page_size
                }]
            }
        elif table_config.table_type == "aggregate":
            # 聚合表格
            if not table_config.dimensions or not table_config.metrics:
                return {"series": []}
            
            # 创建聚合数据
            aggregate_data = self._create_aggregate_table(df, table_config)
            
            if not aggregate_data:
                return {"series": []}
            
            # 将聚合数据转换为DataFrame以便处理
            agg_df = pd.DataFrame(aggregate_data)
            
            # 构建表格列
            columns = []
            for dim in table_config.dimensions:
                if dim in agg_df.columns:
                    columns.append({"text": dim, "width": 120})
            
            for metric in table_config.metrics:
                alias = metric.alias or f"{metric.field}_{metric.calculation}"
                if alias in agg_df.columns:
                    columns.append({"text": alias, "width": 120})
            
            # 构建表格数据
            rows = []
            for _, row in agg_df.iterrows():
                row_data = []
                for dim in table_config.dimensions:
                    if dim in agg_df.columns:
                        row_data.append(str(row.get(dim, "")))
                for metric in table_config.metrics:
                    alias = metric.alias or f"{metric.field}_{metric.calculation}"
                    if alias in agg_df.columns:
                        row_data.append(str(row.get(alias, "")))
                rows.append(row_data)
            
            return {
                "series": [{
                    "type": "table",
                    "data": rows,
                    "columns": columns,
                    "pageSize": table_config.page_size or 20
                }]
            }
        
        return {"series": []}
    
    async def get_chart_data(self, chart_config: ChartConfig) -> ChartDataResponse:
        """获取图表数据"""
        try:
            # 获取原始数据
            if hasattr(chart_config, 'dataset_id') and chart_config.dataset_id:
                # 从数据集获取数据
                from services.dataset_service import dataset_service
                dataset = await dataset_service.get_dataset(chart_config.dataset_id)
                if not dataset:
                    raise Exception("数据集不存在")
                
                from models.chart import DataSource
                data_source = DataSource(**dataset.data_source)
                raw_data = await self.fetch_data(data_source)
            else:
                # 从直接配置的数据源获取数据
                raw_data = await self.fetch_data(chart_config.data_source)
            
            # 处理数据
            processed_data = self.process_chart_data(raw_data, chart_config)
            
            # 生成ECharts配置
            echarts_option = self.generate_echarts_config(chart_config, processed_data)
            
            return ChartDataResponse(
                chart_id=int(chart_config.id),
                chart_type=chart_config.chart_type,
                data=processed_data,
                config=chart_config,
                echarts_option=echarts_option
            )
            
        except Exception as e:
            raise Exception(f"获取图表数据失败: {str(e)}")
    
    async def close(self):
        """关闭HTTP客户端"""
        await self.client.aclose()

# 创建全局服务实例
data_service = DataService()
