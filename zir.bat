@echo off
REM Zir songs: open the private songs folder (drag songs into Ableton or any audio program),
REM then, if you like, caption whatever the speakers play (Ableton, a player, a tab) with the captions tool.
title BashTat Zir songs
cd /d "%~dp0"
for %%p in (bashkir tatar turkish russian) do if not exist "songs\private\%%p" mkdir "songs\private\%%p"
start "" explorer "songs\private"
echo Your songs folder is open: songs\private\^<palace^>. Songs there never go to GitHub.
echo.
choice /c YN /m "Start captions for what the speakers play (Tatar first)"
if errorlevel 2 goto :eof
set PY=python
where python >nul 2>&1 || set PY=py
set PYTHONUNBUFFERED=1
%PY% tools\live_subs\live_subs.py --loopback --prior tt
echo.
pause
