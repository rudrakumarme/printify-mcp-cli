@echo off
REM Printify CLI Wrapper for Windows
REM Usage: printify providers
REM        printify blueprints --limit 10
REM        printify products

setlocal enabledelayedexpansion

REM Get script directory
set SCRIPT_DIR=%~dp0

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python not found. Please install Python 3.9+ and add to PATH
    exit /b 1
)

REM Run the CLI
cd /d "%SCRIPT_DIR%"
python printify_cli.py %*
exit /b %errorlevel%
