@echo off
REM Sales Engineering Insights - app de desktop (local)
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 sei_desktop.py %*) else (python sei_desktop.py %*)
