@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
set "VENV_PY=%CD%\.venv\Scripts\python.exe"
if not exist "%VENV_PY%" (
  echo ERRO: ambiente .venv nao encontrado. Execute INSTALAR_CRIVO18.bat primeiro.
  pause
  exit /b 1
)
if not exist "%CD%\INSTALACAO_VERIFICADA_CRIVO18.txt" (
  echo ERRO: a instalacao ainda nao foi verificada.
  echo Execute INSTALAR_CRIVO18.bat e aguarde a conclusao.
  pause
  exit /b 1
)
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONUTF8=1"
set "PYTHONUNBUFFERED=1"
set "CRIVO_MAX_PDF_BYTES=262144000"
set "CRIVO_MAX_PDF_PAGES=2000"
echo Iniciando CRIVO 18 CLEAN CORE em http://localhost:8527 ...
"%VENV_PY%" -m streamlit run app_crivo18.py --server.address localhost --server.port 8527 --browser.gatherUsageStats false
if errorlevel 1 pause
