@echo off
chcp 65001 > nul
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 snake.py
) else (
    python snake.py
)
if errorlevel 1 (
    echo.
    echo Game could not start. Check that Python 3 is installed.
    pause
)
