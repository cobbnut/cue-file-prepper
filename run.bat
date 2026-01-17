@echo off
REM CUE File Prepper - GUI Application Launcher
REM This batch file launches the PySide6 GUI application

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.x and add it to your system PATH
    pause
    exit /b 1
)

REM Check if PySide6 is installed
python -c "import PySide6" >nul 2>&1
if errorlevel 1 (
    echo PySide6 is not installed. Installing now...
    python -m pip install PySide6
    if errorlevel 1 (
        echo Error: Failed to install PySide6
        pause
        exit /b 1
    )
)

REM Launch the GUI application
python gui.py
pause
