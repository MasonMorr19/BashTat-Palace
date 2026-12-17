@echo off
REM BashTat: fix how the offline voices say the letters ng and dh (Tatar and Bashkir), by ear.
REM Step 1 is a 10-minute listen test, step 2 your pick, step 3 the re-record (hours, offline).
REM Safe to stop at any time: double-click stop_recording.bat, or close this window.
REM Run it again and choose 2 to carry on where it stopped.
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
del /q "palaces\tatar\audio_tat\STOP" 2>nul
del /q "palaces\bashkir\app\audio_bak\STOP" 2>nul
echo.
%PY% tools\letter_fix.py count
echo.
echo   1  Listen test first (about 10 minutes), pick a fix for each letter, then re-record
echo   2  Re-record (or carry on) with the picks you already made
echo   3  Quit
echo.
set /p CH=Choose 1-3: 
if "%CH%"=="3" goto end
if "%CH%"=="2" goto record
if not "%CH%"=="1" (echo Please choose 1, 2 or 3. & goto end)
%PY% tools\letter_fix.py download --ask
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
echo.
echo Making the test clips. A page opens when they are ready.
%PY% tools\letter_fix.py test
if errorlevel 1 goto end
echo.
echo Listen on the page, then type your pick for each letter here.
%PY% tools\letter_fix.py choose
:record
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
echo.
echo Re-recording. To pause at a good point, double-click stop_recording.bat.
%PY% tools\letter_fix.py record
echo.
echo Done for now. To put the new clips on GitHub, run "BashTat push recordings".
:end
pause
