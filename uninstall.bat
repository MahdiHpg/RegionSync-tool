@echo off
title RegionSync - Uninstaller
echo =================================================
echo   RegionSync - Removing Installation
echo =================================================
echo.

schtasks /Delete /TN "RegionSyncStartup" /F >nul 2>&1
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Run" /v "RegionSync" /f >nul 2>&1

powershell -NoProfile -ExecutionPolicy Bypass -Command "foreach ($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) { $p = Join-Path $dir 'RegionSync.lnk'; if (Test-Path $p) { Remove-Item $p -Force } }"

set "INSTALL_DIR=%LOCALAPPDATA%\Programs\RegionSync"
if exist "%INSTALL_DIR%" rmdir /S /Q "%INSTALL_DIR%"

echo [OK] RegionSync uninstalled cleanly.
pause
