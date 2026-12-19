@echo off
cd /d "%~dp0"
if exist "python\python.exe" (
  "python\python.exe" -B -X utf8 -m unittest discover -s uygulama -p test_app.py -v
) else (
  python -B -X utf8 -m unittest discover -s uygulama -p test_app.py -v
)
pause
