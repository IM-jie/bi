#!/bin/bash

echo "正在安装依赖..."
pip3 install -r requirements.txt

echo "初始化数据库..."
aerich init-db

echo "启动BI图表管理系统..."
python3 main.py
