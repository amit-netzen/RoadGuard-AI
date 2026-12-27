@echo off
cd /d "%~dp0"
curl.exe -fsS --max-time 3 http://localhost:8517/_stcore/health >nul 2>nul
if not errorlevel 1 (
    start "" http://localhost:8517
    exit /b
)
echo Keep this window open while using RoadGuard AI.
.venv\Scripts\python.exe -m streamlit run app.py --server.address localhost --server.port 8517 --server.fileWatcherType none --browser.gatherUsageStats false --server.headless false
pause
