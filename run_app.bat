@echo off
REM BashTat: start the Streamlit app (both palaces) and open it in the browser.
REM Double-click this file. Close the black window to stop the app.
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
%PY% -c "import streamlit" >nul 2>&1
if errorlevel 1 (
  echo Installing what the app needs, once...
  %PY% -m pip install -r requirements.txt
  if errorlevel 1 (echo. & echo Could not install. Is Python installed from python.org? & pause & exit /b 1)
)
echo Starting BashTat at http://localhost:8501 ...
%PY% -m streamlit run streamlit_app.py --server.port 8501 --browser.gatherUsageStats false
if errorlevel 1 pause
