@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher nao encontrado. Instale Python 3.11 x64.
  pause
  exit /b 1
)
py -3.11 -m venv .venv
if errorlevel 1 (
  echo Nao foi possivel criar o ambiente Python.
  pause
  exit /b 1
)
(
  echo CENTRAL_URL=https://central-de-inteligencias-2vea.onrender.com
  echo EXECUTION_BRIDGE_LABEL=PC do CEO
  echo EXECUTION_BRIDGE_PAIRING_CODE=
  echo EXECUTION_BRIDGE_TOKEN=
) > .env
echo.
echo Ponte local preparada. Abra .env e cole o codigo de pareamento gerado na Central.
echo Depois execute run.bat.
pause
