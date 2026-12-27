@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe progress.py
if errorlevel 1 pause