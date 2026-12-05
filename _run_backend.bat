title Backend(8001)
cd /d "C:\Users\fgl\Desktop\暑期teamwork\fanzhazhushou-main\fanzhazhushou-main\backend"
REM 原 .venv 已损坏（指向已删除的 Marvis python），改用 WorkBuddy 托管 venv
"C:\Users\fgl\.workbuddy\binaries\python\envs\default\Scripts\python.exe" -m uvicorn app.main:app --host 0.0.0.0 --port 8001
