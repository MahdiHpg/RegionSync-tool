@echo off
:: Ejraye RegionSync ba dastresi Administrator (Fingilish baraye Windows CMD)
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Darkhast dastresi Administrator...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)
cd /d "%~dp0"
start "" pythonw main.py
