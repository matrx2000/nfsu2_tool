@echo off
REM ============================================================
REM  NFSU2 Tool - one-click launcher
REM  - Creates a venv on first run
REM  - Installs PySide6 from requirements.txt
REM  - Launches the GUI
REM ============================================================

setlocal
cd /d "%~dp0"

set "VENV_DIR=.venv"
set "VENV_PY=%VENV_DIR%\Scripts\python.exe"

if not exist "%VENV_PY%" (
    echo [setup] No virtual environment found. Creating one in "%VENV_DIR%"...

    where py >nul 2>nul
    if not errorlevel 1 (
        py -3 -m venv "%VENV_DIR%"
    ) else (
        where python >nul 2>nul
        if errorlevel 1 (
            echo.
            echo [error] Python is not installed or not on PATH.
            echo         Install Python 3.10+ from https://www.python.org/downloads/
            echo         and tick "Add python.exe to PATH" during the install.
            echo.
            pause
            exit /b 1
        )
        python -m venv "%VENV_DIR%"
    )

    if not exist "%VENV_PY%" (
        echo [error] Failed to create virtual environment.
        pause
        exit /b 1
    )

    echo [setup] Upgrading pip...
    "%VENV_PY%" -m pip install --upgrade pip
    if errorlevel 1 (
        echo [error] pip upgrade failed.
        pause
        exit /b 1
    )

    echo [setup] Installing dependencies from requirements.txt...
    "%VENV_PY%" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo [error] Dependency install failed.
        pause
        exit /b 1
    )

    echo [setup] Done.
    echo.
)

echo [run] Launching NFSU2 Tool...
"%VENV_PY%" main.py
set "EXITCODE=%ERRORLEVEL%"

if not "%EXITCODE%"=="0" (
    echo.
    echo [error] App exited with code %EXITCODE%.
    pause
)

endlocal & exit /b %EXITCODE%
