@echo off
REM BashTat: record the Bashkir and Tatar texts that have no clip yet, on this PC, with no internet.
REM Safe to stop at any time: double-click stop_recording.bat (pauses at the next save, 1-3 minutes),
REM or just close this window. Run it again later and it carries on where it stopped.
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
REM the voices (Meta MMS Tatar, Bashkir, Russian) are already on this PC: never go online for them
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
del /q "palaces\tatar\audio_tat\STOP" 2>nul
del /q "palaces\bashkir\app\audio_bak\STOP" 2>nul
echo.
echo   What is still missing:
%PY% tools\audio_gaps.py
echo.
echo   1  Fill the gaps: palace walk, Streamlit rooms, Verb Lab, Grammar  (about 4 hours)
echo   2  The Dictionary and example sentences too                         (many hours, overnight)
echo   3  Just show the table above and quit
echo.
set /p CH=Choose 1-3: 
if "%CH%"=="1" set AREAS=
if "%CH%"=="2" set AREAS=all
if "%CH%"=="3" goto end
if not "%CH%"=="1" if not "%CH%"=="2" (echo Please choose 1, 2 or 3. & goto end)
echo.
echo Recording. To pause at a good point, double-click stop_recording.bat.
echo.
%PY% tools\bashkir_voice\rerecord_bak.py --gaps %AREAS% --chunk 100 --hours 12
if exist "palaces\bashkir\app\audio_bak\STOP" goto update
%PY% tools\tatar_voice\make_audio_tat.py --gaps %AREAS% --chunk 100 --hours 12
:update
echo.
echo Updating the browser page so it plays the new clips...
%PY% tools\build_explorer.py
echo.
%PY% tools\audio_gaps.py
echo.
echo Done for now. To put the new clips on GitHub, type "push" in the BashTat thread.
:end
pause
