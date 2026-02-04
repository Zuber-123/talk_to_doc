@echo off
echo Activting Virtual Environment...
call venv\Scripts\activate
if %errorlevel% neq 0 (
    echo Failed to activate virtual environment. Please check if 'venv' folder exists.
    pause
    exit /b
)

echo Starting Talk To Doc App...
python -m streamlit run app.py
if %errorlevel% neq 0 (
    echo.
    echo An error occurred while running the app.
    pause
)
pause