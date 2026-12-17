@echo off
REM BashTat: put the clips you recorded with record_audio.bat on GitHub.
REM It needs the internet. It never changes your folder or main: it pushes a new branch
REM "recordings-<date>-<time>" and opens the GitHub page to turn it into a pull request.
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
echo.
echo Checking what is new...
%PY% tools\push_recordings.py --dry --no-browser
if errorlevel 1 goto end
echo.
set /p OK=Put these on GitHub now? y/N: 
if /i not "%OK%"=="y" goto end
%PY% tools\push_recordings.py
:end
echo.
pause
