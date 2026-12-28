@echo off
title BashTat - VR dialogue takes (offline voice)
REM Make the VR palace dialogue takes with the offline voices already on this PC. No internet.
REM Reads recordings\session-01-manifest.json and writes recordings\dialogue\offline\<lang>\*.wav
REM Safe to close at any time: run it again and it carries on with the takes still missing.
cd /d "%~dp0"
set PY=python
where python >nul 2>&1 || set PY=py
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
%PY% tools\record_dialogue.py recordings\session-01-manifest.json
echo.
echo Done. The takes are in recordings\dialogue\offline\ and the log is recordings\record_dialogue.log
pause
