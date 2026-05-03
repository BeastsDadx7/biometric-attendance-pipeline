@echo off
echo Starting rebuild of attendance_sync_v4.exe...

:: Use the spec file for consistent build settings
python -m PyInstaller "Keka Sync Tool 3.5 -UAE 4\attendance_sync_v4.spec" --noconfirm

if %errorlevel% neq 0 (
    echo ERROR: Rebuild failed.
    pause
    exit /b %errorlevel%
)

echo.
echo ======================================================
echo Rebuild complete!
echo New executable is in: dist\attendance_sync_v4.exe
echo.
echo To update:
echo 1. Stop the 'KekaCustomSync' service.
echo 2. Copy dist\attendance_sync_v4.exe to the root folder.
echo 3. Start the 'KekaCustomSync' service.
echo ======================================================
pause
