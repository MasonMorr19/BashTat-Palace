@echo off
REM BashTat Text hunt: after you keep texts in the app's "Text hunt" room (or in corpus\open and
REM corpus\private), this turns them into sentences, records them offline (Bashkir and Tatar),
REM updates the app, and puts the OPEN texts and their clips on GitHub when you're online.
REM Private texts and their clips never leave this PC. Safe to stop: double-click stop_recording.bat.
title BashTat text hunt
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
del /q "palaces\tatar\audio_tat\STOP" 2>nul
del /q "palaces\bashkir\app\audio_bak\STOP" 2>nul
echo.
echo   1/4  Cutting your texts into sentences...
%PY% tools\corpus.py build
echo.
echo   2/4  Words from the inbox...
%PY% tools\import_words.py
echo.
echo   3/4  Recording the sentences of your texts (offline; pause with stop_recording.bat)...
%PY% tools\bashkir_voice\rerecord_bak.py --gaps "my texts" --chunk 100 --hours 12
if exist "palaces\bashkir\app\audio_bak\STOP" goto update
%PY% tools\tatar_voice\make_audio_tat.py --gaps "my texts" --chunk 100 --hours 12
:update
%PY% tools\build_explorer.py
echo.
echo   4/4  Saving to GitHub (open texts, your words, new clips; never private texts)...
%PY% tools\push_recordings.py
echo.
echo Done. The new words of your texts are in the hunt folder (hunt\^<language^>-unknown.tsv).
pause
