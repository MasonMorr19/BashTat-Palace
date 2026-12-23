@echo off
rem Records every Turkish dictionary sentence; saves, commits and pushes after each 600.
rem Close the window or press Ctrl+C to pause. Double-click again to go on where it stopped.
title BashTat - Turkish sentences, 600 at a time
cd /d "%~dp0"
set PYTHONUTF8=1
python tools\turkish_voice\record_batches.py %*
echo.
echo Finished or paused. You can close this window.
pause
