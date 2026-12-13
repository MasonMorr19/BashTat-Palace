@echo off
REM BashTat live captions. Pick how the captioner hears the sound.
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
echo.
echo   1  A browser tab (YouTube, TV page)  - opens the share page
echo   2  VB-Cable (all PC sound)            - needs VB-Cable installed
echo   3  Microphone
echo   4  A YouTube link (live, nothing saved)
echo.
set /p CH=Choose 1-4: 
set /p PR=Lean towards ba, tt or ru (Enter = ba): 
if "%PR%"=="" set PR=ba
if "%CH%"=="1" goto tab
if "%CH%"=="2" goto cable
if "%CH%"=="3" goto mic
if "%CH%"=="4" goto yt
echo Please choose 1, 2, 3 or 4.
goto end
:tab
%PY% tools\live_subs\live_subs.py --tab --prior %PR%
goto end
:cable
%PY% tools\live_subs\live_subs.py --mic --device "CABLE Output" --prior %PR%
goto end
:mic
%PY% tools\live_subs\live_subs.py --mic --prior %PR%
goto end
:yt
set /p YT=Paste the YouTube link: 
%PY% tools\live_subs\live_subs.py --youtube "%YT%" --prior %PR%
:end
pause
