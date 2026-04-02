@echo off
REM ASL Recognition - Train with Combined Datasets (Images + Videos)

echo ======================================================================
echo ASL RECOGNITION - COMBINED DATASETS TRAINING
echo ======================================================================
echo.
echo This script will train the model using BOTH datasets:
echo   1. Image dataset (archive(2)) - 87,000 images
echo   2. Video dataset (archive) - 11,980 videos
echo.
echo Note: Video processing can take additional time (30-60 minutes)
echo.
echo ======================================================================
echo.

REM Activate conda environment if needed
if exist "..\myenv\Scripts\activate.bat" (
    echo Activating conda environment...
    call ..\myenv\Scripts\activate.bat
    echo.
)

REM Verify OpenCV is installed
echo Checking dependencies...
python -c "import cv2; print('OpenCV version:', cv2.__version__)" 2>nul
if errorlevel 1 (
    echo.
    echo WARNING: OpenCV not found!
    echo Installing opencv-python...
    pip install opencv-python
    echo.
)

echo.
echo ======================================================================
echo STARTING COMBINED TRAINING
echo ======================================================================
echo.
echo You will be prompted to choose:
echo   - Type 'y' to include video frames (slower, more data)
echo   - Type 'n' to use images only (faster, recommended)
echo.
echo Training time estimates:
echo   - Images only: 30-40 min (GPU) or 2-4 hours (CPU)
echo   - With videos: 1-2 hours (GPU) or 3-5 hours (CPU)
echo.
timeout /t 5

python train_combined_datasets.py

if errorlevel 1 (
    echo.
    echo ======================================================================
    echo ERROR: Training failed!
    echo ======================================================================
    echo.
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo TRAINING COMPLETE!
echo ======================================================================
echo.
echo Model saved to: model\asl_combined_model.h5
echo Training plots: training_history_combined.png
echo.
echo To use this model, update backend\config.py:
echo   model_path = "model/asl_combined_model.h5"
echo.
echo Next steps:
echo 1. Test model: python test_model.py
echo 2. Start application: START_APP.bat
echo.
echo ======================================================================
pause
