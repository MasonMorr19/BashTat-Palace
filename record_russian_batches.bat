@echo off
rem Records every Russian example sentence; saves, commits and pushes after each 600.
rem Close the window or press Ctrl+C to pause. Double-click again to go on where it stopped.
title BashTat - Russian sentences, 600 at a time
cd /d "%~dp0"
set PYTHONUTF8=1
python tools\turkish_voice\record_batches.py --lang russian %*
echo.
echo Finished or paused. You can close this window.
pause
