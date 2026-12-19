@echo off
cd /d "%~dp0"
echo Dang khoi dong UIT SQL Judge tai http://127.0.0.1:8000 ...
start "" http://127.0.0.1:8000
".venv\Scripts\python.exe" app.py
pause
