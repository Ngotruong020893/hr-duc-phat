@echo off
chcp 65001 >nul
cd /d "%~dp0"
"..\_CONG_CU\.venv\Scripts\python.exe" -B dashboard\may_chu.py --that --mo
pause
