@echo off
REM Install all required dependencies for ASL Recognition

echo ======================================================================
echo ASL RECOGNITION - INSTALLING DEPENDENCIES
echo ======================================================================
echo.

REM Activate conda environment if it exists
if exist "..\myenv\Scripts\activate.bat" (
    echo Activating conda environment: myenv
    call ..\myenv\Scripts\activate.bat
    echo.
) else (
    echo Using system Python
    echo.
)

echo Installing required packages...
echo This may take 5-10 minutes depending on your internet connection
echo.
timeout /t 3

REM Install all requirements
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ======================================================================
    echo ERROR: Installation failed!
    echo ======================================================================
    echo.
    echo Try installing packages individually:
    echo   pip install tensorflow
    echo   pip install numpy pillow matplotlib
    echo   pip install fastapi uvicorn
    echo   pip install streamlit opencv-python
    echo   pip install requests autocorrect pyttsx3
    echo.
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo INSTALLATION COMPLETE!
echo ======================================================================
echo.
echo Verifying installation...
python -c "import tensorflow; print(f'TensorFlow: {tensorflow.__version__}')"
python -c "import numpy; print(f'NumPy: {numpy.__version__}')"
python -c "import cv2; print(f'OpenCV: {cv2.__version__}')"
python -c "import streamlit; print(f'Streamlit: {streamlit.__version__}')"
python -c "import fastapi; print(f'FastAPI: {fastapi.__version__}')"
echo.
echo All packages installed successfully!
echo.
echo Next step: Train the model
echo   python train_complete.py
echo.
echo Or use the automated script:
echo   TRAIN_MODEL.bat
echo.
pause
