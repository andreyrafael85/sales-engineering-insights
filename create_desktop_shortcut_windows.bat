@echo off
REM Creates the desktop shortcut for the app (Windows)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0create_desktop_shortcut_windows.ps1"
