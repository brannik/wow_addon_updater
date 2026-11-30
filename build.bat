@echo off
echo ==========================================
echo WoW Addon Updater - Build Script
echo ==========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Install PyInstaller if needed
echo Installing/updating PyInstaller...
pip install --upgrade pyinstaller --break-system-packages
if errorlevel 1 (
    echo WARNING: pip install failed, trying without --break-system-packages
    pip install --upgrade pyinstaller
    if errorlevel 1 (
        echo ERROR: Failed to install PyInstaller
        pause
        exit /b 1
    )
)
echo.

REM Run the build script
echo Building executable...
python build_exe.py
if errorlevel 1 (
    echo.
    echo BUILD FAILED
    pause
    exit /b 1
)

echo.
echo ==========================================
echo BUILD SUCCESSFUL!
echo ==========================================
echo.
echo Executable location: release\WoWAddonUpdater.exe
echo.
pause