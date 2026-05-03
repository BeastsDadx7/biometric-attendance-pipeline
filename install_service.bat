@echo off
set SERVICE_NAME=KekaCustomSync
set EXE_PATH=%~dp0attendance_sync_v4.exe

echo [1/3] Checking for Administrator privileges...
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Administrative permissions confirmed.
) else (
    echo ERROR: Please run this script as Administrator.
    pause
    exit /b 1
)

echo [2/3] Installing Windows Service: %SERVICE_NAME%...
sc create %SERVICE_NAME% binPath= "%EXE_PATH%" start= auto DisplayName= "Keka Custom Attendance Sync"
if %errorLevel% == 0 (
    echo Service created successfully.
) else (
    echo ERROR: Failed to create service. It might already exist.
)

echo [3/3] Starting Service...
sc start %SERVICE_NAME%
if %errorLevel% == 0 (
    echo Service started successfully!
) else (
    echo ERROR: Failed to start service.
)

echo.
echo ======================================================
echo Installation Complete! 
echo The tool is now running as a background service.
echo You can check logs in: %~dp0attendance_sync.log
echo ======================================================
pause
