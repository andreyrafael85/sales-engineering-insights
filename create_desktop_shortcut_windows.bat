@echo off
REM Cria o atalho do app na Area de Trabalho (Windows)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0create_desktop_shortcut_windows.ps1"
