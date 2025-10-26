#!/usr/bin/env python3
"""
BI图表管理系统测试脚本
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_api():
    """测试API功能"""
    print("🚀 开始测试BI图表管理系统...")
    
    # 等待服务启动
    print("⏳ 等待服务启动...")
    time.sleep(2)
    
    try:
        # 测试健康检查
        print("1. 测试健康检查...")
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ 健康检查通过")
        else:
            print("❌ 健康检查失败")
            return
        
        # 测试获取示例数据
        print("2. 测试获取示例数据...")
        response = requests.get(f"{BASE_URL}/api/demo/sample-data")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 示例数据获取成功，包含 {len(data)} 个数据集")
        else:
            print("❌ 示例数据获取失败")
            return
        
        # 测试创建图表
        print("3. 测试创建图表...")
        chart_config = {
            "name": "测试销售图表",
            "description": "这是一个测试图表",
            "chart_type": "line",
            "data_source": {
                "url": f"{BASE_URL}/api/demo/sample-data",
                "method": "GET",
                "data_path": "sales_data"
            },
            "field_mapping": {
                "x_axis": "date",
                "y_axis": "sales",
                "color_by": "region"
            }
        }
        
        response = requests.post(f"{BASE_URL}/api/charts/", json=chart_config)
        if response.status_code == 200:
            chart = response.json()
            chart_id = chart["id"]
            print(f"✅ 图表创建成功，ID: {chart_id}")
        else:
            print(f"❌ 图表创建失败: {response.text}")
            return
        
        # 测试获取图表数据
        print("4. 测试获取图表数据...")
        response = requests.get(f"{BASE_URL}/api/data/chart/{chart_id}")
        if response.status_code == 200:
            chart_data = response.json()
            print(f"✅ 图表数据获取成功，数据条数: {len(chart_data['data'])}")
        else:
            print(f"❌ 图表数据获取失败: {response.text}")
            return
        
        # 测试获取图表列表
        print("5. 测试获取图表列表...")
        response = requests.get(f"{BASE_URL}/api/charts/")
        if response.status_code == 200:
            charts = response.json()
            print(f"✅ 图表列表获取成功，共 {len(charts)} 个图表")
        else:
            print(f"❌ 图表列表获取失败: {response.text}")
            return
        
        print("\n🎉 所有测试通过！BI图表管理系统运行正常。")
        print(f"🌐 访问地址: {BASE_URL}")
        print(f"📚 API文档: {BASE_URL}/docs")
        
    except requests.exceptions.ConnectionError:
        print("❌ 无法连接到服务器，请确保服务已启动")
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")

if __name__ == "__main__":
    test_api()
