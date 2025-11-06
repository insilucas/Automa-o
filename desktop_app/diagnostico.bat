@echo off
cls
echo.
echo ===============================================
echo   DIAGNOSTICO - Excel para Neogrid
echo ===============================================
echo.

echo [1/4] Verificando Python...
py --version
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    pause
    exit /b 1
)
echo.

echo [2/4] Verificando PySide6...
py -c "import PySide6; print('PySide6 versao:', PySide6.__version__)" 2>nul
if errorlevel 1 (
    echo [AVISO] PySide6 nao encontrado!
    echo.
    echo Instalando PySide6...
    py -m pip install PySide6
    echo.
)

echo [3/4] Verificando outras dependencias...
py -c "import pandas, openpyxl, yaml" 2>nul
if errorlevel 1 (
    echo [AVISO] Dependencias faltando!
    echo.
    echo Instalando dependencias...
    py -m pip install -r requirements.txt
    echo.
)

echo [4/4] Testando interface grafica...
echo.
py test_gui.py

if errorlevel 1 (
    echo.
    echo [ERRO] Teste falhou!
    echo.
    echo Tente:
    echo 1. py -m pip install --upgrade PySide6
    echo 2. py -m pip install -r requirements.txt --force-reinstall
    pause
    exit /b 1
)

echo.
echo ===============================================
echo   Diagnostico concluido!
echo   Tudo OK para executar a aplicacao.
echo ===============================================
pause

