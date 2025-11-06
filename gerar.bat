@echo off
REM Script para gerar arquivos TXT Neogrid
REM Uso: gerar.bat "planilha.xlsx" RELCLI 12345678901234

if "%~1"=="" (
    echo.
    echo Uso: gerar.bat "planilha.xlsx" LAYOUTS CNPJ_FILIAL [CNPJ_IND]
    echo.
    echo Exemplos:
    echo   gerar.bat "dados.xlsx" RELCLI 12345678901234
    echo   gerar.bat "dados.xlsx" RELCLI,RELEST,RELPRO 12345678901234
    echo   gerar.bat "vendas.xlsx" VENDAS 12345678901234 03887830009046
    echo.
    exit /b 1
)

set EXCEL_FILE=%~1
set LAYOUTS=%~2
set CNPJ_FILIAL=%~3
set CNPJ_IND=%~4

REM Ativa ambiente virtual e executa geração
call .venv\Scripts\activate.bat

if "%~4"=="" (
    py engine/excel2neogrid.py --generate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL%
) else (
    py engine/excel2neogrid.py --generate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL% --cnpj-ind %CNPJ_IND%
)

echo.
echo Arquivos gerados na pasta: out\
pause

