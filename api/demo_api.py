from fastapi import APIRouter
from typing import Dict, Any, List
import random
from datetime import datetime, timedelta

demo_router = APIRouter()

@demo_router.get("/sample-data")
async def get_sample_data():
    """获取示例数据"""
    return {
        "sales_data": generate_sales_data(),
        "user_data": generate_user_data(),
        "product_data": generate_product_data()
    }

def generate_sales_data() -> List[Dict[str, Any]]:
    """生成销售数据"""
    categories = ["电子产品", "服装", "食品", "图书", "家居"]
    regions = ["北京", "上海", "广州", "深圳", "杭州"]
    products = ["iPhone 15", "MacBook Pro", "Nike Air", "Adidas Ultra", "小米手机", "华为P60", "联想笔记本", "戴尔显示器"]
    
    data = []
    for i in range(100):
        product = random.choice(products)
        data.append({
            "id": i + 1,
            "date": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d"),
            "year_month": (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%Y-%m"),
            "category": random.choice(categories),
            "region": random.choice(regions),
            "product_name": product,
            "product_code": f"P{str(i+1).zfill(4)}",
            "sales": round(random.uniform(1000, 50000), 2),
            "profit": round(random.uniform(100, 5000), 2),
            "quantity": random.randint(1, 100),
            "unit_price": round(random.uniform(50, 2000), 2),
            "cost": round(random.uniform(30, 1500), 2),
            "discount": round(random.uniform(0, 0.3), 2),
            "customer_count": random.randint(1, 50)
        })
    
    return data

def generate_user_data() -> List[Dict[str, Any]]:
    """生成用户数据"""
    genders = ["男", "女"]
    ages = list(range(18, 65))
    
    data = []
    for i in range(30):
        data.append({
            "id": i + 1,
            "name": f"用户{i + 1}",
            "age": random.choice(ages),
            "gender": random.choice(genders),
            "city": random.choice(["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安"]),
            "income": round(random.uniform(3000, 30000), 2),
            "registration_date": (datetime.now() - timedelta(days=random.randint(0, 1000))).strftime("%Y-%m-%d")
        })
    
    return data

def generate_product_data() -> List[Dict[str, Any]]:
    """生成产品数据"""
    categories = ["手机", "电脑", "平板", "耳机", "充电器"]
    brands = ["苹果", "华为", "小米", "三星", "OPPO"]
    
    data = []
    for i in range(25):
        data.append({
            "id": i + 1,
            "name": f"{random.choice(brands)} {random.choice(categories)} {i + 1}",
            "category": random.choice(categories),
            "brand": random.choice(brands),
            "price": round(random.uniform(100, 10000), 2),
            "stock": random.randint(0, 1000),
            "rating": round(random.uniform(3.0, 5.0), 1),
            "sales_count": random.randint(0, 10000)
        })
    
    return data

@demo_router.get("/demo-charts")
async def get_demo_charts():
    """获取演示图表配置"""
    return [
        {
            "name": "销售趋势图",
            "description": "展示各地区的销售趋势",
            "chart_type": "line",
            "data_source": {
                "url": "/api/demo/sample-data",
                "method": "GET",
                "data_path": "sales_data"
            },
            "field_mapping": {
                "x_axis": "date",
                "y_axis": "sales",
                "color_by": "region",
                "metric_configs": [
                    {
                        "field": "sales",
                        "calculation": "sum",
                        "alias": "总销售额"
                    }
                ]
            }
        },
        {
            "name": "产品分类统计",
            "description": "各产品分类的销售情况",
            "chart_type": "bar",
            "data_source": {
                "url": "/api/demo/sample-data",
                "method": "GET",
                "data_path": "sales_data"
            },
            "field_mapping": {
                "x_axis": "category",
                "y_axis": "sales",
                "color_by": "region",
                "metric_configs": [
                    {
                        "field": "sales",
                        "calculation": "sum",
                        "alias": "销售额"
                    },
                    {
                        "field": "quantity",
                        "calculation": "sum",
                        "alias": "销售数量"
                    }
                ]
            }
        },
        {
            "name": "用户年龄分布",
            "description": "用户年龄分布饼图",
            "chart_type": "pie",
            "data_source": {
                "url": "/api/demo/sample-data",
                "method": "GET",
                "data_path": "user_data"
            },
            "field_mapping": {
                "x_axis": "age",
                "y_axis": "income",
                "metric_configs": [
                    {
                        "field": "income",
                        "calculation": "avg",
                        "alias": "平均收入"
                    }
                ]
            }
        },
        {
            "name": "销售数据表格",
            "description": "销售数据详细表格",
            "chart_type": "table",
            "data_source": {
                "url": "/api/demo/sample-data",
                "method": "GET",
                "data_path": "sales_data"
            },
            "field_mapping": {
                "table_config": {
                    "table_type": "view",
                    "page_size": 20
                }
            }
        },
        {
            "name": "地区销售汇总表",
            "description": "按地区聚合的销售数据",
            "chart_type": "table",
            "data_source": {
                "url": "/api/demo/sample-data",
                "method": "GET",
                "data_path": "sales_data"
            },
            "field_mapping": {
                "table_config": {
                    "table_type": "aggregate",
                    "dimensions": ["region", "category"],
                    "metrics": [
                        {
                            "field": "sales",
                            "calculation": "sum",
                            "alias": "总销售额"
                        },
                        {
                            "field": "quantity",
                            "calculation": "sum",
                            "alias": "总数量"
                        },
                        {
                            "field": "profit",
                            "calculation": "avg",
                            "alias": "平均利润"
                        }
                    ],
                    "page_size": 20
                }
            }
        }
    ]
