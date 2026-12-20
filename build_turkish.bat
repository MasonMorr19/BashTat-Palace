@echo off
REM Gul (Turkish Mind): after you edit the Turkiye Vault in Obsidian, double-click this file.
REM It rebuilds the app data from the vault, checks it, and offers to start the app.
cd /d "%~dp0"
chcp 65001 >nul
set PY=python
where python >nul 2>&1 || set PY=py
echo [1/3] Vault to files...
%PY% tools\turkish_vault.py build || goto :fail
echo [2/3] Files to app data (checks the Tatar twins)...
%PY% tools\build_turkish_mind.py || goto :fail
%PY% tools\paint\make_prompts.py
echo [3/3] Checking...
%PY% tools\turkish_vault.py check || goto :fail
%PY% tools\build_turkish_mind.py --check || goto :fail
echo.
echo Done. Your edits are in the app data.
choice /c YN /m "Start the app now (pick Turkish Mind in the sidebar)"
if errorlevel 2 exit /b 0
call run_app.bat
exit /b 0
:fail
echo.
echo Something in the vault needs fixing: read the message above (it names the note and the problem).
pause
exit /b 1
