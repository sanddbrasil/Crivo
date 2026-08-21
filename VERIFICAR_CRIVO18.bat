@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "PY=%CD%\.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" verificar_crivo18.py
if errorlevel 1 pause
