@echo off
REM Pauses record_audio.bat at its next save point (every 100 clips, about 1-3 minutes).
REM Nothing is lost: run record_audio.bat again later to carry on.
cd /d "%~dp0"
echo stop> "palaces\tatar\audio_tat\STOP"
echo stop> "palaces\bashkir\app\audio_bak\STOP"
if exist "palaces\turkish\audio_tr" echo stop> "palaces\turkish\audio_tr\STOP"
echo The recording will pause at its next save point (within about 3 minutes).
echo You can close its window once it says it is pausing, or let it finish the page update.
pause
