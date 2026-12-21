@echo off
REM Turkish captions for a show in a browser tab: Turkish line with English under it, offline.
REM A page opens: press Share a tab, pick the show's tab, keep "Also share tab audio" on (Chrome or Edge).
title BashTat Turkish captions
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
set PYTHONUNBUFFERED=1
%PY% tools\live_subs\live_subs.py --tab --lang tr --alpha 0.75 --lines 2 --font 24
echo.
echo Captions are saved in your Desktop folder "BashTat Captions\Turkish".
pause
