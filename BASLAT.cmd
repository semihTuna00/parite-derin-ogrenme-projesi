@echo off
cd /d "%~dp0"
title Parite
echo Parite - http://127.0.0.1:8791
echo Kapatmak icin bu pencereyi kapatin.
if exist "python\python.exe" (
  "python\python.exe" -B -X utf8 "uygulama\app.py" --open
) else (
  python -B -X utf8 "uygulama\app.py" --open
)
if errorlevel 1 pause
