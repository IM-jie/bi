import re
from typing import Dict, Any, List, Optional
from urllib.parse import urlparse
import json

class ValidationError(Exception):
    """验证错误异常"""
    pass

class DataValidator:
    """数据验证器"""
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """验证URL格式"""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    @staticmethod
    def validate_json_string(json_str: str) -> bool:
        """验证JSON字符串格式"""
        try:
            json.loads(json_str)
            return True
        except:
            return False
    
    @staticmethod
    def validate_chart_config(config: Dict[str, Any]) -> List[str]:
        """验证图表配置"""
        errors = []
        
        # 验证必填字段
        required_fields = ['name', 'chart_type']
        for field in required_fields:
            if not config.get(field):
                errors.append(f"缺少必填字段: {field}")
        
        # 验证图表类型
        valid_chart_types = ['line', 'bar', 'pie', 'table']
        if config.get('chart_type') not in valid_chart_types:
            errors.append(f"无效的图表类型: {config.get('chart_type')}")
        
        # 验证数据源配置（数据集ID或直接数据源配置）
        dataset_id = config.get('dataset_id')
        data_source = config.get('data_source')
        
        if not dataset_id and not data_source:
            errors.append("必须指定数据集ID或数据源配置")
        elif dataset_id and data_source:
            errors.append("不能同时指定数据集ID和数据源配置")
        elif data_source:
            # 验证直接数据源配置
            if not data_source.get('url'):
                errors.append("数据源URL不能为空")
            elif not DataValidator.validate_url(data_source['url']):
                errors.append("数据源URL格式无效")
        
        # 验证请求方法（仅在使用直接数据源时）
        if data_source:
            valid_methods = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']
            if data_source.get('method') and data_source['method'] not in valid_methods:
                errors.append(f"无效的请求方法: {data_source.get('method')}")
        
        # 验证字段映射
        field_mapping = config.get('field_mapping', {})
        chart_type = config.get('chart_type')
        
        if chart_type in ['line', 'bar']:
            if not field_mapping.get('x_axis') or not field_mapping.get('y_axis'):
                errors.append("折线图和柱状图需要指定X轴和Y轴字段")
        
        elif chart_type == 'pie':
            if not field_mapping.get('x_axis') or not field_mapping.get('y_axis'):
                errors.append("饼图需要指定分类字段和数值字段")
        
        return errors
    
    @staticmethod
    def validate_data_source_config(config: Dict[str, Any]) -> List[str]:
        """验证数据源配置"""
        errors = []
        
        if not config.get('url'):
            errors.append("数据源URL不能为空")
        elif not DataValidator.validate_url(config['url']):
            errors.append("数据源URL格式无效")
        
        # 验证请求头格式
        if config.get('headers'):
            if isinstance(config['headers'], str):
                if not DataValidator.validate_json_string(config['headers']):
                    errors.append("请求头格式无效，应为JSON格式")
        
        # 验证请求参数格式
        if config.get('params'):
            if isinstance(config['params'], str):
                if not DataValidator.validate_json_string(config['params']):
                    errors.append("请求参数格式无效，应为JSON格式")
        
        # 验证请求体格式
        if config.get('body'):
            if isinstance(config['body'], str):
                if not DataValidator.validate_json_string(config['body']):
                    errors.append("请求体格式无效，应为JSON格式")
        
        return errors

class ErrorHandler:
    """错误处理器"""
    
    @staticmethod
    def handle_validation_error(errors: List[str]) -> Dict[str, Any]:
        """处理验证错误"""
        return {
            "error": "validation_error",
            "message": "数据验证失败",
            "details": errors
        }
    
    @staticmethod
    def handle_data_fetch_error(error: Exception) -> Dict[str, Any]:
        """处理数据获取错误"""
        return {
            "error": "data_fetch_error",
            "message": "数据获取失败",
            "details": str(error)
        }
    
    @staticmethod
    def handle_chart_generation_error(error: Exception) -> Dict[str, Any]:
        """处理图表生成错误"""
        return {
            "error": "chart_generation_error",
            "message": "图表生成失败",
            "details": str(error)
        }
    
    @staticmethod
    def handle_not_found_error(resource: str, resource_id: str) -> Dict[str, Any]:
        """处理资源未找到错误"""
        return {
            "error": "not_found",
            "message": f"{resource}不存在",
            "details": f"ID: {resource_id}"
        }

class DataProcessor:
    """数据处理器"""
    
    @staticmethod
    def clean_data(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """清理数据"""
        cleaned_data = []
        
        for item in data:
            if not isinstance(item, dict):
                continue
            
            cleaned_item = {}
            for key, value in item.items():
                # 清理键名
                clean_key = re.sub(r'[^\w\u4e00-\u9fff]', '_', str(key))
                clean_key = re.sub(r'_+', '_', clean_key).strip('_')
                
                # 处理值
                if value is None:
                    cleaned_item[clean_key] = None
                elif isinstance(value, (str, int, float, bool)):
                    cleaned_item[clean_key] = value
                elif isinstance(value, (list, dict)):
                    cleaned_item[clean_key] = value
                else:
                    cleaned_item[clean_key] = str(value)
            
            cleaned_data.append(cleaned_item)
        
        return cleaned_data
    
    @staticmethod
    def extract_nested_data(data: Any, path: str) -> Any:
        """从嵌套数据中提取指定路径的数据"""
        if not path:
            return data
        
        keys = path.split('.')
        current = data
        
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            elif isinstance(current, list) and key.isdigit():
                index = int(key)
                if 0 <= index < len(current):
                    current = current[index]
                else:
                    return None
            else:
                return None
        
        return current
    
    @staticmethod
    def convert_data_types(data: List[Dict[str, Any]], field_mapping: Dict[str, Any]) -> List[Dict[str, Any]]:
        """转换数据类型"""
        converted_data = []
        
        for item in data:
            converted_item = {}
            
            for key, value in item.items():
                # 尝试转换数值类型
                if isinstance(value, str):
                    # 尝试转换为数字
                    try:
                        if '.' in value:
                            converted_item[key] = float(value)
                        else:
                            converted_item[key] = int(value)
                    except ValueError:
                        # 保持字符串类型
                        converted_item[key] = value
                else:
                    converted_item[key] = value
            
            converted_data.append(converted_item)
        
        return converted_data
