@echo off
REM Script para validar planilha Excel
REM Uso: validar.bat "planilha.xlsx" RELCLI 12345678901234

if "%~1"=="" (
    echo.
    echo Uso: validar.bat "planilha.xlsx" LAYOUTS CNPJ_FILIAL [CNPJ_IND]
    echo.
    echo Exemplos:
    echo   validar.bat "dados.xlsx" RELCLI 12345678901234
    echo   validar.bat "dados.xlsx" RELCLI,RELEST 12345678901234
    echo   validar.bat "vendas.xlsx" VENDAS 12345678901234 03887830009046
    echo.
    exit /b 1
)

set EXCEL_FILE=%~1
set LAYOUTS=%~2
set CNPJ_FILIAL=%~3
set CNPJ_IND=%~4

REM Ativa ambiente virtual e executa validação
call .venv\Scripts\activate.bat

if "%~4"=="" (
    py engine/excel2neogrid.py --validate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL%
) else (
    py engine/excel2neogrid.py --validate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL% --cnpj-ind %CNPJ_IND%
)

pause

