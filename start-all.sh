#!/bin/bash

echo "🚀 启动BI图表管理系统..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安装，请先安装Python3"
    exit 1
fi

# 检查Node.js环境
if ! command -v node &> /dev/null; then
    echo "❌ Node.js 未安装，请先安装Node.js"
    exit 1
fi

# 检查MySQL连接
echo "🔍 检查MySQL连接..."
python3 -c "
import pymysql
try:
    conn = pymysql.connect(host='localhost', user='root', password='123456', database='bi_charts')
    conn.close()
    print('✅ MySQL连接正常')
except Exception as e:
    print(f'❌ MySQL连接失败: {e}')
    print('请确保MySQL服务已启动，并创建bi_charts数据库')
    exit(1)
"

# 安装后端依赖
echo "📦 安装后端依赖..."
pip3 install -r requirements.txt

# 初始化数据库
echo "🗄️ 初始化数据库..."
aerich init-db

# 启动后端服务（后台运行）
echo "🔧 启动后端服务..."
python3 main.py &
BACKEND_PID=$!

# 等待后端启动
sleep 5

# 进入前端目录并安装依赖
echo "📦 安装前端依赖..."
cd frontend
npm install

# 启动前端服务
echo "🎨 启动前端服务..."
npm run dev &
FRONTEND_PID=$!

echo "✅ 服务启动完成！"
echo "🌐 前端地址: http://localhost:3000"
echo "🔧 后端地址: http://localhost:8000"
echo "📚 API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
trap "echo '🛑 正在停止服务...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT
wait
