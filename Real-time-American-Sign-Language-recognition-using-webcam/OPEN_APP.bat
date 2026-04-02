@echo off
echo ========================================
echo ASL Recognition System
echo ========================================
echo.
echo Starting Backend Server...
start "ASL Backend" cmd /k "python -m backend.main"
timeout /t 3 /nobreak >nul
echo.
echo Starting Frontend Server...
start "ASL Frontend" cmd /k "streamlit run frontend/app.py"
timeout /t 3 /nobreak >nul
echo.
echo ========================================
echo System Started Successfully!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:8501
echo.
echo Opening browser...
timeout /t 2 /nobreak >nul
start http://localhost:8501
echo.
echo Press any key to exit this window...
pause >nul
