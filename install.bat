@echo off
title RegionSync - Windows Installer
echo =================================================
echo   RegionSync - Local Windows Installation
echo =================================================
echo.

set "INSTALL_DIR=%LOCALAPPDATA%\Programs\RegionSync"
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

if exist "dist\RegionSync.exe" (
    echo [1/2] Copying RegionSync.exe to "%INSTALL_DIR%"...
    copy /Y "dist\RegionSync.exe" "%INSTALL_DIR%\RegionSync.exe" >nul
    xcopy /E /I /Y "assets" "%INSTALL_DIR%\assets" >nul

    echo [2/2] Creating Start Menu & Desktop shortcuts...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "$ws = New-Object -ComObject WScript.Shell; foreach ($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) { $sc = $ws.CreateShortcut((Join-Path $dir 'RegionSync.lnk')); $sc.TargetPath = '%INSTALL_DIR%\RegionSync.exe'; $sc.WorkingDirectory = '%INSTALL_DIR%'; $sc.IconLocation = '%INSTALL_DIR%\assets\icon.ico'; $sc.Save() }"
) else (
    echo [1/3] Copying source files to "%INSTALL_DIR%"...
    xcopy /E /I /Y "core" "%INSTALL_DIR%\core" >nul
    xcopy /E /I /Y "ui" "%INSTALL_DIR%\ui" >nul
    xcopy /E /I /Y "assets" "%INSTALL_DIR%\assets" >nul
    copy /Y "main.py" "%INSTALL_DIR%\main.py" >nul
    copy /Y "run_widget.bat" "%INSTALL_DIR%\run_widget.bat" >nul

    echo [2/3] Installing Python requirements...
    pip install -r requirements.txt --quiet

    echo [3/3] Creating Start Menu & Desktop shortcuts...
    powershell -NoProfile -ExecutionPolicy Bypass -Command "$ws = New-Object -ComObject WScript.Shell; $pyw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source; if (-not $pyw) { $pyw = (Get-Command python.exe).Source }; foreach ($dir in @([Environment]::GetFolderPath('Desktop'), [Environment]::GetFolderPath('Programs'))) { $sc = $ws.CreateShortcut((Join-Path $dir 'RegionSync.lnk')); $sc.TargetPath = $pyw; $sc.Arguments = '\"%INSTALL_DIR%\main.py\"'; $sc.WorkingDirectory = '%INSTALL_DIR%'; $sc.IconLocation = '%INSTALL_DIR%\assets\icon.ico'; $sc.Save() }"
)

echo.
echo [OK] RegionSync installed successfully!
echo [INFO] To enable auto-start on Windows boot, open Settings inside the widget.
pause
