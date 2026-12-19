@echo off
title SHUFFLE-Traker 1.01c
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv || python -m venv .venv || goto fail
)
".venv\Scripts\python.exe" -c "import numpy,mss,tkinter,PIL,cv2" 2>nul
if errorlevel 1 ".venv\Scripts\python.exe" -m pip install "numpy>=1.26,<3" "mss>=9,<11" "pillow>=10" "opencv-python-headless>=4.9,<5.1"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto fail
exit /b
:fail
echo Setup or startup failed. Use Windows Python 3.12 with Tk and pip installed.
pause
exit /b 1
