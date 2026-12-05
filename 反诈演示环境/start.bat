@echo off
chcp 65001 >nul
title 反诈助手主动监控演示环境 (8002)
cd /d "%~dp0"

set PY=C:\Users\fgl\.workbuddy\binaries\python\envs\default\Scripts\python.exe
if not exist "%PY%" (
    echo [ERROR] 未找到 Python 环境: %PY%
    pause
    exit /b 1
)

echo [INFO] 启动演示环境，首次启动需加载模型约 10-30 秒...
start "" http://127.0.0.1:8002
"%PY%" server.py --host 127.0.0.1 --port 8002
pause
