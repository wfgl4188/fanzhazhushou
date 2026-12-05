@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [INFO] 重新下载模型（仅当 models 目录缺失或损坏时使用）
python -m pip install modelscope -q
python -c "from modelscope import snapshot_download; snapshot_download('Qwen/Qwen3-0.6B', local_dir=r'models\explainer')"
python -c "from modelscope import snapshot_download; snapshot_download('Qwen/Qwen3Guard-Gen-0.6B', local_dir=r'models\guard')"
echo [INFO] 完成
pause