@echo off
title BashTat - Illustrated walks - local audio and painting monitor
cd /d "%~dp0"
set PYTHONUTF8=1
set BASHTAT_PAINT_THREADS=4
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
python -u tools\nature_media.py
if errorlevel 1 goto end
if exist palaces\STOP_NATURE goto end
python tools\paint\make_prompts.py
if errorlevel 1 goto end
python tools\build_explorer.py
:end
pause
