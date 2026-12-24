@echo off
REM BashTat Net as an Obsidian vault: writes obsidian\BashTat Net (open it in Obsidian with "Open folder as vault").
REM Your own notes under "## My notes" are kept when you run this again.
title BashTat Net to Obsidian
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
set PYTHONUNBUFFERED=1
%PY% tools\build_net.py
%PY% tools\net_obsidian.py %*
start "" explorer "obsidian"
echo.
pause
