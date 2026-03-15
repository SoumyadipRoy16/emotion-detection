@echo off
REM Quick Start Script for Emotion Detection System
REM Windows Command Line / PowerShell

echo ======================================
echo Emotion Detection System - Quick Start
echo ======================================
echo.

REM Navigate to project
cd /d c:\Users\subho\Desktop\emotion-detection-system
echo ✓ Navigated to project directory

REM Create virtual environment
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

REM Activate virtual environment
call venv\Scripts\activate.bat
echo ✓ Virtual environment activated

REM Install dependencies
echo Installing dependencies... (this may take 2-3 minutes)
pip install --upgrade pip setuptools wheel > nul 2>&1
pip install -r requirements.txt
echo ✓ Dependencies installed

REM Create necessary directories
if not exist data mkdir data
if not exist logs mkdir logs
if not exist assets\models mkdir assets\models
echo ✓ Directory structure created

REM Create .env if doesn't exist
if not exist .env (
    copy .env.example .env
    echo ✓ .env file created
) else (
    echo ✓ .env file already exists
)

REM Display instructions
echo.
echo ======================================
echo Setup Complete!
echo ======================================
echo.
echo To start the application, run:
echo   streamlit run app.py
echo.
echo The app will open at: http://localhost:8501
echo.
echo Press Enter to start the application...
pause

REM Run the Streamlit app
streamlit run app.py
