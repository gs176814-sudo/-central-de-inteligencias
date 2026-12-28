@echo off
cd /d %~dp0
where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher nao encontrado. Instale Python 3.11 x64 em python.org e marque Add Python to PATH.
  pause
  exit /b 1
)
py -3.11 -m venv .venv
if errorlevel 1 (
  echo Python 3.11 x64 nao encontrado. Instale-o e execute novamente.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
  echo Falha ao instalar MetaTrader5. Verifique Python 3.11 x64 e conexao.
  pause
  exit /b 1
)
.venv\Scripts\python.exe init_config.py
echo.
echo Abra o arquivo .env e copie MT5_BRIDGE_TOKEN para Render > Environment > MT5_BRIDGE_TOKEN.
echo Depois abra o terminal MT5, faca login manualmente e execute run.bat.
pause
