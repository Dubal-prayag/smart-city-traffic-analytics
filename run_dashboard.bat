@echo off
title Smart City Big Data Analytics & Visualization Dashboard
echo ========================================================
echo  Smart City Traffic & Accident Big Data Analytics System
echo ========================================================
echo.

:: Check if virtual environment exists, if not, create one
if not exist .venv (
    echo [1/3] Creating Python Virtual Environment (.venv)...
    python -m venv .venv
    echo [2/3] Installing dependencies from requirements.txt...
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

echo.
echo [3/3] Launching Streamlit Dashboard...
echo Dashboard will open in your default browser at http://localhost:8501
echo Press Ctrl+C in this terminal window to stop the dashboard.
echo.
streamlit run dashboard/app.py

pause
