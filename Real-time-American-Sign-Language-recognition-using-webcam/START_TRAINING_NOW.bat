@echo off
echo ======================================================================
echo STARTING ASL MODEL TRAINING
echo ======================================================================
echo.
echo Training with 87,000 images from archive(2)
echo This will take 30-40 minutes with GPU or 2-4 hours with CPU
echo.
echo Press Ctrl+C to cancel
echo.
timeout /t 3
python train_complete.py
pause
