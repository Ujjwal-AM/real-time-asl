@echo off
REM ASL Recognition - Complete Training Workflow
REM This script will verify setup, train model, and test it

echo ======================================================================
echo ASL RECOGNITION - AUTOMATED TRAINING WORKFLOW
echo ======================================================================
echo.

REM Activate conda environment if needed
if exist "myenv\Scripts\activate.bat" (
    echo Activating conda environment...
    call myenv\Scripts\activate.bat
    echo.
)

REM Step 1: Verify setup
echo [1/3] Verifying setup...
echo ----------------------------------------------------------------------
python setup_and_verify.py
if errorlevel 1 (
    echo.
    echo ERROR: Setup verification failed!
    echo Please fix the issues above and try again.
    pause
    exit /b 1
)
echo.
echo.

REM Step 2: Train model
echo [2/3] Training model...
echo ----------------------------------------------------------------------
echo This may take 20-40 minutes with GPU or 2-4 hours with CPU
echo Press Ctrl+C to cancel
echo.
timeout /t 5
python train_complete.py
if errorlevel 1 (
    echo.
    echo ERROR: Training failed!
    pause
    exit /b 1
)
echo.
echo.

REM Step 3: Test model
echo [3/3] Testing model...
echo ----------------------------------------------------------------------
python test_model.py
if errorlevel 1 (
    echo.
    echo ERROR: Testing failed!
    pause
    exit /b 1
)
echo.
echo.

REM Success
echo ======================================================================
echo TRAINING COMPLETE!
echo ======================================================================
echo.
echo Model saved to: model\asl_model.h5
echo Training plots: training_history.png
echo Test results: test_results.png
echo.
echo Next steps:
echo 1. Start backend: python -m backend.main
echo 2. Start frontend: streamlit run frontend/app.py
echo 3. Test with webcam!
echo.
echo ======================================================================
pause
