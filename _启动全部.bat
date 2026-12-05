@echo off
chcp 65001 >nul
title 反诈助手 - 一键启动三端
cd /d "%~dp0"

echo ============================================
echo   反诈助手 一键启动（各自独立窗口，可常驻）
echo   8001 后端 / 8002 演示端 / 5173 小程序H5
echo ============================================
echo.

echo [1/3] 后端 API 8001 ...
start "Backend-8001" cmd /k ""%~dp0_run_backend.bat""
timeout /t 3 >nul

echo [2/3] 演示端 8002（MacBERT 加载约 10-30s，会自动开浏览器）...
start "Demo-8002" cmd /k ""%~dp0反诈演示环境\start.bat""
timeout /t 3 >nul

echo [3/3] 小程序 H5 5173（会自动开浏览器）...
start "MP-H5-5173" cmd /k ""%~dp0_run_mp_h5.bat""

echo.
echo 三个服务已在独立窗口中启动，请勿关闭这些窗口。
echo.
echo   小程序 H5 : http://localhost:5173/#/pages/index/index
echo   演示端    : http://127.0.0.1:8002
echo   后端文档  : http://127.0.0.1:8001/docs
echo.
echo 若端口被占用，先在对应窗口 Ctrl+C 停止，或任务管理器结束占用进程。
pause
