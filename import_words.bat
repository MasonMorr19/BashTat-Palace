@echo off
REM BashTat word inbox: imports the words you collected offline (inbox\bashkir.tsv, inbox\tatar.tsv,
REM inbox\turkish.tsv, and any bashtat-inbox-*.tsv the app saved to your Downloads), then rebuilds the app.
title BashTat word inbox
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
%PY% tools\import_words.py
%PY% tools\build_explorer.py
echo.
echo Done. New words are in the Dictionary and the "my words" list of record_audio.bat.
pause
