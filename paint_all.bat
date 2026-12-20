@echo off
REM Paints every missing picture of Bashkort, Tatar and Turkish Mind offline, in this window.
REM Pause with stop_painting.bat; run this again to carry on where it stopped.
title BashTat painting pictures
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
set HF_HUB_OFFLINE=1
%PY% tools\paint\make_prompts.py
%PY% tools\paint\paint_all.py %*
pause
