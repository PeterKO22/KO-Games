@echo off
REM KO Games 启动脚本 (Windows)

cd /d "%~dp0"

echo 🎮 启动 KO Games...
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到 Python，请先安装 Python 3
    pause
    exit /b 1
)

REM 检查必要文件
if not exist "game_server.py" (
    echo ❌ 错误: 未找到 game_server.py
    pause
    exit /b 1
)

REM 启动服务器
echo 🚀 正在启动游戏服务器...
python game_server.py

pause

