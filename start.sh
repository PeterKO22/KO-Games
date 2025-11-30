#!/bin/bash
# KO Games 启动脚本

cd "$(dirname "$0")"

echo "🎮 启动 KO Games..."
echo ""

# 检查Python版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 python3，请先安装 Python 3"
    exit 1
fi

# 检查必要文件
if [ ! -f "game_server.py" ]; then
    echo "❌ 错误: 未找到 game_server.py"
    exit 1
fi

# 启动服务器
echo "🚀 正在启动游戏服务器..."
python3 game_server.py

