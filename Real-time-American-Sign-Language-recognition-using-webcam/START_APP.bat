@echo off
REM ASL Recognition - Start Application
REM This script starts both backend and frontend servers

echo ======================================================================
echo ASL RECOGNITION - STARTING APPLICATION
echo ======================================================================
echo.

REM Check if model exists
if not exist "model\asl_model.h5" (
    echo ERROR: Model file not found!
    echo.
    echo Please train the model first:
    echo   python train_complete.py
    echo.
    echo Or use the training batch file:
    echo   TRAIN_MODEL.bat
    echo.
    pause
    exit /b 1
)

echo Model found: model\asl_model.h5
echo.

REM Activate conda environment if needed
if exist "..\myenv\Scripts\activate.bat" (
    echo Activating conda environment...
    call ..\myenv\Scripts\activate.bat
    echo.
)

echo Starting servers...
echo.
echo Backend will start on: http://localhost:8000
echo Frontend will start on: http://localhost:8501
echo.
echo Press Ctrl+C in each window to stop the servers
echo.
timeout /t 3

REM Start backend in new window
start "ASL Backend Server" cmd /k "cd /d %~dp0 && python -m backend.main"

REM Wait a bit for backend to start
timeout /t 5

REM Start frontend in new window
start "ASL Frontend App" cmd /k "cd /d %~dp0 && streamlit run frontend/app.py"

echo.
echo ======================================================================
echo SERVERS STARTED!
echo ======================================================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:8501
echo.
echo The frontend should open in your browser automatically.
echo If not, open: http://localhost:8501
echo.
echo To stop: Close both command prompt windows
echo ======================================================================
echo.
