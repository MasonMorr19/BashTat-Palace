@echo off
REM Pauses paint_all.bat after the picture it is painting now. Nothing is lost.
cd /d "%~dp0"
echo stop> "palaces\STOP_PAINT"
echo The painting will pause after the current picture. Run paint_all.bat again to carry on.
pause
