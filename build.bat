@echo off
title RegionSync Builder & Installer
echo =================================================
echo   RegionSync - Build EXE and Windows Installer
echo =================================================
echo.

where pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing PyInstaller...
    pip install pyinstaller --quiet
)

echo [1/2] Building RegionSync.exe...
pyinstaller --noconfirm --noupx --onefile --windowed --uac-admin --name "RegionSync" --icon "assets/icon.ico" --add-data "core;core" --add-data "ui;ui" --add-data "assets;assets" main.py

if %errorlevel% neq 0 (
    echo [ERROR] PyInstaller build failed.
    pause
    exit /b 1
)
echo [OK] Built dist\RegionSync.exe

set "ISCC="
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"

if defined ISCC (
    echo [2/2] Compiling Windows Installer with Inno Setup...
    "%ISCC%" "installer\RegionSync.iss"
    if %errorlevel% equ 0 (
        echo [OK] Installer ready inside dist\ folder!
    ) else (
        echo [ERROR] Inno Setup compilation failed.
    )
) else (
    echo [INFO] Inno Setup 6 not found. Standalone dist\RegionSync.exe is ready.
    echo [INFO] To build Setup.exe locally, install Inno Setup 6 or use GitHub Releases.
)
pause
