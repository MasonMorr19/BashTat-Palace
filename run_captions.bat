@echo off
REM BashTat live captions. Pick how the captioner hears the sound and which language to expect.
REM Captions (with English under them) are saved in Desktop\BashTat Captions\<language>.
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
echo.
echo   Language: ba Bashkir, tt Tatar, ru Russian, tl Tagalog, tr Turkish
set /p PR=Which language (Enter = ba): 
if "%PR%"=="" set PR=ba
set LANGARG=--prior %PR%
if /i "%PR%"=="tl" set LANGARG=--lang tl
if /i "%PR%"=="tr" set LANGARG=--lang tr
set /p SEE=See-through strip to lay over the video? y/N: 
set LOOK=
if /i "%SEE%"=="y" set LOOK=--alpha 0.75
if "%CH%"=="1" goto tab
if "%CH%"=="2" goto cable
if "%CH%"=="3" goto mic
if "%CH%"=="4" goto yt
echo Please choose 1, 2, 3 or 4.
goto end
:tab
%PY% tools\live_subs\live_subs.py --tab %LANGARG% %LOOK%
goto end
:cable
%PY% tools\live_subs\live_subs.py --mic --device "CABLE Output" %LANGARG% %LOOK%
goto end
:mic
%PY% tools\live_subs\live_subs.py --mic %LANGARG% %LOOK%
goto end
:yt
set /p YT=Paste the YouTube link: 
%PY% tools\live_subs\live_subs.py --youtube "%YT%" %LANGARG% %LOOK%
:end
echo.
echo Captions are saved in your Desktop folder "BashTat Captions".
pause
