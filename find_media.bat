@echo off
REM BashTat: find radio stations and podcasts in Tatar, Bashkir and Turkish, and keep only what plays.
REM Needs the internet (about 5 minutes). Then open the app: room "Radio & podcasts".
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
%PY% tools\find_media.py
%PY% tools\build_channels.py
echo.
echo To put the list on GitHub, ask Claude in the BashTat thread.
pause
