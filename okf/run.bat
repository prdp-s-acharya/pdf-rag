@echo off
setlocal enabledelayedexpansion

if "%~1"=="" (
    echo Usage: %~nx0 ^<path-to-folder-with-documents^> [output-directory] [--force]
    exit /b 1
)

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"

if not exist "%SCRIPT_DIR%\pdf_to_okf" (
    echo Error: python package 'pdf_to_okf' not found alongside run.bat
    exit /b 1
)

set "VENV_DIR=%SCRIPT_DIR%\.venv"
if not exist "%VENV_DIR%" (
    echo Creating virtual environment...
    python -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo Error: Failed to create virtual environment.
        exit /b 1
    )
)

call "%VENV_DIR%\Scripts\activate.bat"
if errorlevel 1 (
    echo Error: Failed to activate virtual environment.
    exit /b 1
)

pip install -q -r "%SCRIPT_DIR%\requirements.txt"
if errorlevel 1 (
    echo Error: Failed to install requirements.
    exit /b 1
)

if defined PYTHONPATH (
    set "PYTHONPATH=%SCRIPT_DIR%;%PYTHONPATH%"
) else (
    set "PYTHONPATH=%SCRIPT_DIR%"
)

python -m pdf_to_okf.parser %*

