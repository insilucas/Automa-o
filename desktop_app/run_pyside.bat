@echo off
echo Iniciando aplicacao desktop Excel para Neogrid (PySide6)...
echo.

REM Verifica se Python esta instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado. Instale Python 3.8+ e tente novamente.
    pause
    exit /b 1
)

REM Instala dependencias se necessario
if not exist "..\venv\" (
    echo Criando ambiente virtual...
    python -m venv ..\venv
)

echo Ativando ambiente virtual...
call ..\venv\Scripts\activate.bat

echo Instalando dependencias...
pip install -q -r requirements.txt

echo.
echo Executando aplicacao PySide6...
python MainWindow.py

pause

