@echo off
REM Brain Frame - Unified Start Script
REM This script starts both the Flask backend and serves the React frontend build

echo Starting Brain Frame IQ Test Website...
echo.

REM Check if virtual environment exists, if not create it
if not exist "backend\venv" (
    echo Creating Python virtual environment...
    python -m venv backend\venv
)

REM Activate virtual environment and install dependencies
echo Installing backend dependencies...
call backend\venv\Scripts\activate.bat
pip install -r backend\requirements.txt

REM Check if database exists and has questions, if not populate it
echo Checking database...
python backend\populate_db.py

REM Build frontend if not already built
if not exist "frontend\build" (
    echo Building frontend...
    cd frontend
    npm ci
    npm run build
    cd ..
)

echo.
echo Starting Flask server on http://localhost:5000
echo Press Ctrl+C to stop
echo.

python backend\app.py