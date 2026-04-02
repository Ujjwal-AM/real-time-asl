@echo off
echo ======================================================================
echo FIXING TENSORFLOW - Application Control Issue
echo ======================================================================
echo.
echo The error "Application Control policy has blocked this file" means
echo Windows security is blocking TensorFlow DLL files.
echo.
echo This script will:
echo 1. Uninstall current TensorFlow
echo 2. Install TensorFlow CPU-only version (more compatible)
echo.
pause

echo.
echo Uninstalling TensorFlow...
python -m pip uninstall tensorflow -y

echo.
echo Installing TensorFlow CPU version...
python -m pip install tensorflow-cpu

echo.
echo ======================================================================
echo DONE!
echo ======================================================================
echo.
echo Now try training again:
echo   python train_complete.py
echo.
pause
