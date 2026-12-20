@echo off
REM BashTat paint: paint pictures for loci and pook places in your browser (http://127.0.0.1:8766).
REM Close this window to stop.
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
%PY% tools\paint\make_prompts.py
%PY% tools\paint\paint.py
pause
