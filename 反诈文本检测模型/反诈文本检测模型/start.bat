@echo off
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.10+ first.
    pause
    exit /b 1
)

python -c "import fastapi, uvicorn, torch, transformers" >nul 2>nul
if errorlevel 1 (
    echo [INFO] First run, installing dependencies...
    python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
)

echo [INFO] Starting anti-fraud text detection service...
python -m app.server --preload
pause