@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>nul
if not errorlevel 1 (
    py -3 iris.py
) else (
    python -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>nul
    if errorlevel 1 (
        echo IRIS needs Python 3.10 or newer. See README.md for setup.
        pause
        exit /b 1
    )
    python iris.py
)
if errorlevel 1 pause
