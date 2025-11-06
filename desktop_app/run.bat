@echo off
cls
echo.
echo ===============================================
echo   EXCEL CONVERTER - CONVERSOR DESKTOP
echo   Versao Profissional 2.0
echo ===============================================
echo.

REM Verifica Python
py --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    echo.
    echo Instale Python 3.8+ de: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Verifica PySide6
py -c "import PySide6" >nul 2>&1
if errorlevel 1 (
    echo [1/3] Instalando PySide6...
    py -m pip install -q PySide6
) else (
    echo [1/3] PySide6 OK
)

REM Verifica outras dependencias
py -c "import pandas, openpyxl, yaml" >nul 2>&1
if errorlevel 1 (
    echo [2/3] Instalando dependencias...
    py -m pip install -q pandas openpyxl pyyaml
) else (
    echo [2/3] Dependencias OK
)

echo [3/3] Iniciando aplicacao...
echo.

py ExcelConverter.py

if errorlevel 1 (
    echo.
    echo ===============================================
    echo   ERRO AO INICIAR
    echo ===============================================
    echo.
    echo Execute o diagnostico para mais detalhes:
    echo    diagnostico.bat
    echo.
    pause
)
