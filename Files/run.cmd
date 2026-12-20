@echo off
chcp 65001 >nul
echo Starting MIDWAY Assistant / 正在启动 MIDWAY Assistant
title MIDWAY Assistant 1.03t
cd /d "%~dp0"
if exist "Runtime\python.exe" goto portable
if not exist ".venv\Scripts\python.exe" (
 py -3.12 -m venv .venv || python -m venv .venv || goto fail
)
".venv\Scripts\python.exe" -c "import numpy,mss,tkinter,PIL,cv2" 2>nul
if errorlevel 1 echo Installing dependencies / 正在安装依赖
if errorlevel 1 ".venv\Scripts\python.exe" -m pip install "numpy==2.2.6" "mss>=9,<11" "pillow>=10" "opencv-python-headless==4.12.0.88"
if errorlevel 1 goto fail
if not exist ".venv\Scripts\pythonw.exe" goto fail
start "" ".venv\Scripts\pythonw.exe" -E -s -B boot.py
if errorlevel 1 goto fail
exit /b
:portable
if not exist "Runtime\pythonw.exe" goto damaged
start "" "Runtime\pythonw.exe" -E -s -B boot.py
if errorlevel 1 goto damaged
exit /b 0
:damaged
echo All You Can Eat startup failed. Extract the entire ZIP to a fresh folder.
echo 自助餐版启动失败。请将整个 ZIP 解压至新文件夹。
pause
exit /b 1
:fail
echo https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe
echo Setup or startup failed. Use Windows Python 3.12 with Tk and pip installed.
echo 安装或启动失败。请安装带有 Tk 和 pip 的 Windows 版 Python 3.12。
echo Press any key to exit / 按任意键退出
pause >nul
exit /b 1
