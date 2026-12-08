@echo off
setlocal
cd /d "%~dp0"
set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
if not errorlevel 1 set "PY=py -3"
if not defined PY (
    python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1
    if not errorlevel 1 set "PY=python"
)
if not defined PY goto python_erro
%PY% -c "import pygame; assert pygame.version.vernum >= (2, 6, 0) and pygame.version.vernum < (3, 0, 0)" >nul 2>&1
if errorlevel 1 (
    %PY% -m pip install -r requirements.txt
    if errorlevel 1 goto erro
)
%PY% main.py
if errorlevel 1 goto erro
exit /b 0
:python_erro
echo Python 3.10 ou superior nao encontrado.
pause
exit /b 1
:erro
echo Nao foi possivel iniciar o jogo. Confira a mensagem acima.
pause
exit /b 1
