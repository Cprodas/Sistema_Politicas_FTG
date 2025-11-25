@echo off
REM Run this on Windows. It will try to create a venv, install requirements, and run the app, then open the browser.
SET PY=python
%PY% -V >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
  echo Python no encontrado. Asegurate de tener Python instalado y agregado al PATH.
  pause
  exit /b 1
)

REM create venv if not exists
if not exist "venv\Scripts\activate.bat" (
  %PY% -m venv venv
  call venv\Scripts\activate.bat
  pip install -r requirements.txt
) else (
  call venv\Scripts\activate.bat
)

start "" "http://127.0.0.1:5000/"
python app.py
