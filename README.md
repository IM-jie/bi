# BI图表管理系统

一个基于FastAPI + Tortoise ORM + MySQL + Vue3 + ECharts的BI数据可视化系统，支持多种图表类型和外部数据源。

## 功能特性

- 📊 **多种图表类型**: 支持折线图、柱状图、饼图和表格
- 🔗 **外部数据源**: 支持从HTTP接口获取数据
- ⚙️ **灵活配置**: 支持字段映射、维度配置等
- 🎨 **现代化界面**: Vue3 + Element Plus + ECharts
- 🔍 **数据验证**: 完整的数据验证和错误处理
- 📈 **实时刷新**: 支持图表数据实时刷新
- 💾 **数据持久化**: MySQL数据库存储图表配置

### 🆕 高级功能

- ✂️ **字符串操作**: X轴和维度字段支持截取、替换、大小写转换等操作
- 📊 **统计计算**: Y轴支持计数、求和、平均值、最大值、最小值、去重计数
- 🧮 **衍生指标**: 支持基于现有字段的数学运算生成新指标（加减乘除）
- 📋 **表格展示**: 支持视图表格（原始数据）和聚合表格（按维度聚合）
- 🔄 **数据聚合**: 支持多维度数据聚合统计
- 🗄️ **数据集管理**: 独立的数据集配置，减少图表创建时的重复工作

## 技术栈

- **后端**: FastAPI, Tortoise ORM, MySQL, Pydantic
- **前端**: Vue3, Element Plus, ECharts, Vite
- **数据库**: MySQL
- **数据处理**: Pandas, httpx
- **数据验证**: 自定义验证器

## 快速开始

### 1. 环境准备

确保已安装以下软件：
- Python 3.8+
- Node.js 16+
- MySQL 5.7+

### 2. 数据库配置

创建MySQL数据库：

```sql
CREATE DATABASE bi_charts CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

修改 `database.py` 中的数据库连接配置：

```python
DATABASE_URL = "mysql://username:password@localhost:3306/bi_charts"
```

### 3. 启动后端服务

```bash
# 安装Python依赖
pip install -r requirements.txt

# 初始化数据库
aerich init-db

# 启动后端服务
python main.py
```

### 4. 启动前端服务

```bash
# 进入前端目录
cd frontend

# 安装前端依赖
npm install

# 启动前端开发服务器
npm run dev
```

### 5. 访问应用

- 前端界面: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## API文档

启动服务后，可以访问以下地址查看API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 使用说明

### 1. 创建图表

1. 点击"新建图表"按钮
2. 填写图表基本信息（名称、类型、描述）
3. 配置数据源（接口URL、请求方法、请求头等）
4. 设置字段映射（X轴、Y轴、维度、指标等）
5. 点击"测试数据源"验证配置
6. 保存图表

### 2. 查看图表

1. 在左侧列表中选择图表
2. 系统会自动获取数据并渲染图表
3. 可以点击"刷新"按钮更新数据

### 3. 管理图表

- **编辑**: 选择图表后可以修改配置
- **删除**: 点击删除按钮移除图表
- **搜索**: 使用搜索框按名称筛选图表
- **筛选**: 使用类型筛选器按图表类型筛选

## 数据源配置

### 支持的请求方法
- GET
- POST
- PUT
- PATCH
- DELETE

### 数据路径配置
如果API返回的数据结构如下：
```json
{
  "code": 200,
  "data": {
    "items": [
      {"name": "A", "value": 100},
      {"name": "B", "value": 200}
    ]
  }
}
```

可以设置数据路径为: `data.items`

### 请求头配置
支持JSON格式的请求头配置：
```json
{
  "Authorization": "Bearer your-token",
  "Content-Type": "application/json"
}
```

## 字段映射说明

### 基础字段映射
- **X轴字段**: 用于X轴的数据字段
- **Y轴字段**: 用于Y轴的数据字段
- **维度字段**: 用于分组或筛选的字段
- **指标字段**: 用于计算的数值字段
- **分组字段**: 用于数据分组的字段
- **颜色分组字段**: 用于区分不同系列的颜色字段

### 字符串操作
- **截取字符串**: 指定开始位置和长度截取字符串
- **替换字符串**: 将指定字符串替换为新字符串
- **去除空格**: 去除字符串首尾空格
- **转大写/小写**: 转换字符串大小写

### 统计计算
- **计数**: 统计记录数量
- **求和**: 计算字段总和
- **平均值**: 计算字段平均值
- **最大值**: 获取字段最大值
- **最小值**: 获取字段最小值
- **去重计数**: 统计不重复值的数量

### 衍生指标
- 基于现有字段通过数学运算生成新指标
- 支持加减乘除四则运算
- 公式示例: `field1 + field2`, `sales - cost`, `profit / sales * 100`

### 表格展示
- **视图表格**: 直接展示原始数据
- **聚合表格**: 按指定维度聚合统计数据

### 数据集管理
- **数据集配置**: 独立管理数据源配置，支持测试连接和字段预览
- **图表关联**: 创建图表时可直接选择已配置的数据集
- **字段复用**: 数据集字段信息可被多个图表复用
- **配置简化**: 减少图表创建时的重复配置工作

## 示例数据

系统提供了示例数据接口，可以用于测试：

- 销售数据: `/api/demo/sample-data`
- 用户数据: `/api/demo/sample-data`
- 产品数据: `/api/demo/sample-data`

## 项目结构

```
bi/
├── main.py                 # 主应用文件
├── requirements.txt        # 依赖文件
├── models/                 # 数据模型
│   ├── __init__.py
│   └── chart.py
├── services/               # 业务逻辑
│   ├── __init__.py
│   ├── chart_service.py
│   └── data_service.py
├── api/                    # API路由
│   ├── __init__.py
│   ├── chart_api.py
│   ├── data_api.py
│   └── demo_api.py
├── utils/                  # 工具类
│   ├── __init__.py
│   └── validators.py
└── static/                 # 静态文件
    └── index.html
```

## 开发说明

### 添加新的图表类型

1. 在 `models/chart.py` 中的 `ChartType` 枚举添加新类型
2. 在 `services/data_service.py` 的 `generate_plotly_config` 方法中添加处理逻辑
3. 在前端 `static/index.html` 中添加对应的图标和名称

### 扩展数据源支持

1. 在 `services/data_service.py` 中扩展 `fetch_data` 方法
2. 添加新的数据源类型支持（如数据库、文件等）

### 自定义验证规则

1. 在 `utils/validators.py` 中添加新的验证方法
2. 在相应的服务中调用验证方法

## 注意事项

1. 当前使用内存存储图表配置，重启服务后数据会丢失
2. 生产环境建议使用数据库存储配置
3. 外部数据源需要确保网络连通性
4. 大量数据时建议添加分页和缓存机制

## 许可证

MIT License
