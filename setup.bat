@echo off
REM Quick Setup Script for Binance Futures Trading Bot (Windows)
REM Run: setup.bat

setlocal enabledelayedexpansion

echo.
echo ================================================================
echo Binance Futures Trading Bot - Quick Setup (Windows)
echo ================================================================
echo.

REM Check Python version
echo Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo  Found Python %PYTHON_VERSION%
echo.

REM Create virtual environment
echo Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo  Virtual environment created
) else (
    echo  Virtual environment already exists
)
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo  Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip --quiet
echo  pip upgraded
echo.

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet
echo  Dependencies installed
echo.

REM Check .env file
echo Checking .env file...
if not exist ".env" (
    echo  Creating .env from .env.example...
    copy .env.example .env >nul
    echo  WARNING: Please edit .env and add your Binance testnet credentials:
    echo    - BINANCE_API_KEY
    echo    - BINANCE_API_SECRET
    echo    Get credentials from: https://testnet.binancefuture.com
) else (
    echo  .env file exists
)
echo.

REM Test installation
echo Testing installation...
python -m bot --help >nul 2>&1
if errorlevel 1 (
    echo  WARNING: Installation test failed (missing .env credentials?)
) else (
    echo  Installation successful!
)
echo.

echo ================================================================
echo Next Steps:
echo ================================================================
echo.
echo 1. Edit .env with your Binance testnet credentials:
echo    notepad .env
echo.
echo 2. Run your first order:
echo    python -m bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.1
echo.
echo 3. Check the logs:
echo    type logs\logs.log
echo.
echo 4. For more help:
echo    python -m bot --help
echo    type README.md
echo.
echo ================================================================
echo Setup completed!
echo ================================================================
echo.
pause
