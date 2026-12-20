@echo off
REM BashTat, the one app: runs in your browser at http://localhost:8600 (no internet needed).
REM Keep this window open while you study; close it to stop.
cd /d "%~dp0"
title BashTat
python tools\serve.py
if errorlevel 1 pause
