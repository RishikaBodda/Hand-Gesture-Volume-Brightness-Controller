@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3.11 -m venv .venv || goto error
)
if not exist .venv\ready (
  .venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
  echo installed>.venv\ready
)
.venv\Scripts\python.exe main.py %* || goto error
exit /b 0
:error
echo Check the error above and see README.txt for help.
pause
exit /b 1
