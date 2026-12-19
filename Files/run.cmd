@echo off
chcp 65001 >nul
echo Starting MIDWAY Assistant / 正在启动 MIDWAY Assistant
title MIDWAY Assistant 1.03c
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv || python -m venv .venv || goto fail
)
".venv\Scripts\python.exe" -c "import numpy,mss,tkinter,PIL,cv2" 2>nul
if errorlevel 1 echo Installing dependencies / 正在安装依赖
if errorlevel 1 ".venv\Scripts\python.exe" -m pip install "numpy>=1.26,<3" "mss>=9,<11" "pillow>=10" "opencv-python-headless>=4.9,<5.1"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto fail
exit /b
:fail
echo Setup or startup failed. Use Windows Python 3.12 with Tk and pip installed.
echo 安装或启动失败。请安装带有 Tk 和 pip 的 Windows 版 Python 3.12。
echo Press any key to exit / 按任意键退出
pause >nul
exit /b 1
