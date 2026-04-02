@echo off
echo ======================================================================
echo ASL RECOGNITION - TRAINING WITH MYENV ENVIRONMENT
echo ======================================================================
echo.

REM Activate myenv conda environment
echo Activating myenv environment...
call ..\myenv\Scripts\activate.bat

echo.
echo Environment activated!
echo.

REM Install TensorFlow in myenv if not already installed
echo Checking TensorFlow installation...
python -c "import tensorflow" 2>nul
if errorlevel 1 (
    echo TensorFlow not found in myenv. Installing...
    pip install tensorflow pillow matplotlib opencv-python
    echo.
)

echo.
echo ======================================================================
echo STARTING TRAINING
echo ======================================================================
echo.
echo Dataset: 87,000 images from archive(2)
echo Training time: 30-40 min (GPU) or 2-4 hours (CPU)
echo.
echo Press Ctrl+C to cancel
echo.
timeout /t 3

python train_complete.py

if errorlevel 1 (
    echo.
    echo ======================================================================
    echo ERROR: Training failed!
    echo ======================================================================
    echo.
    echo If you see "Application Control" error, try:
    echo   pip install tensorflow-cpu
    echo   python train_complete.py
    echo.
) else (
    echo.
    echo ======================================================================
    echo TRAINING COMPLETE!
    echo ======================================================================
    echo.
    echo Model saved to: model\asl_model.h5
    echo Training plots: training_history.png
    echo.
    echo Next steps:
    echo 1. Test model: python test_model.py
    echo 2. Start app: START_APP.bat
    echo.
)

pause
