@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0"
set "MARKER=%CD%\INSTALACAO_VERIFICADA_CRIVO18.txt"
set "BASEPY="
set "VENV_PY=%CD%\.venv\Scripts\python.exe"
if exist "%MARKER%" del /q "%MARKER%" >nul 2>nul
for /f "usebackq delims=" %%P in (`py -3.14 -c "import sys; print(sys.executable)" 2^>nul`) do set "BASEPY=%%P"
if not defined BASEPY for /f "usebackq delims=" %%P in (`py -3.13 -c "import sys; print(sys.executable)" 2^>nul`) do set "BASEPY=%%P"
if not defined BASEPY for /f "usebackq delims=" %%P in (`py -3.12 -c "import sys; print(sys.executable)" 2^>nul`) do set "BASEPY=%%P"
if not defined BASEPY for /f "usebackq delims=" %%P in (`py -3.11 -c "import sys; print(sys.executable)" 2^>nul`) do set "BASEPY=%%P"
if not defined BASEPY for /f "usebackq delims=" %%P in (`python -c "import sys; print(sys.executable)" 2^>nul`) do set "BASEPY=%%P"
if not defined BASEPY (
  echo ERRO: Python 3.11 a 3.14 nao localizado.
  goto :erro
)
if not exist "%VENV_PY%" "%BASEPY%" -m venv ".venv"
if errorlevel 1 goto :erro
"%VENV_PY%" -m pip install --disable-pip-version-check --upgrade "pip>=25.1" "setuptools>=80,<83" "wheel>=0.46,<1"
if errorlevel 1 goto :erro
"%VENV_PY%" -m pip install --disable-pip-version-check --requirement requirements_crivo18.txt
if errorlevel 1 goto :erro
"%VENV_PY%" -m pip install --disable-pip-version-check --no-build-isolation --editable ".[dev]"
if errorlevel 1 goto :erro
"%VENV_PY%" -m pip check
if errorlevel 1 goto :erro
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
"%VENV_PY%" verificar_crivo18.py
if errorlevel 1 goto :erro
>"%MARKER%" echo CRIVO 18.2.0 SEMANTIC HARDENED CLEAN CORE - verificacao concluida
echo.
echo INSTALACAO CONCLUIDA. Inicie por INICIAR_CRIVO18.bat
echo Gemini e Groq sao opcionais e usados somente quando a nuvem e autorizada.
pause
exit /b 0
:erro
echo.
echo A INSTALACAO OU VERIFICACAO FALHOU.
pause
exit /b 1
