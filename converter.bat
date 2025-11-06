@echo off
REM Script interativo para conversão Excel -> Neogrid
REM Uso: converter.bat

echo ========================================
echo    Excel para Neogrid - Conversor
echo ========================================
echo.

REM Solicita arquivo Excel
set /p EXCEL_FILE="Digite o caminho do arquivo Excel: "
if "%EXCEL_FILE%"=="" (
    echo Erro: Arquivo Excel nao informado!
    pause
    exit /b 1
)

REM Solicita CNPJ Filial
set /p CNPJ_FILIAL="Digite o CNPJ da Filial (sem formatacao): "
if "%CNPJ_FILIAL%"=="" (
    echo Erro: CNPJ Filial nao informado!
    pause
    exit /b 1
)

REM Solicita layouts
echo.
echo Layouts disponiveis:
echo   1 - RELCLI (Clientes)
echo   2 - RELEST (Estabelecimentos)
echo   3 - RELPRO (Produtos)
echo   4 - RELVEN (Vendedores)
echo   5 - VENDAS
echo   6 - Todos
echo.
set /p OPCAO="Escolha o layout (1-6): "

if "%OPCAO%"=="1" set LAYOUTS=RELCLI
if "%OPCAO%"=="2" set LAYOUTS=RELEST
if "%OPCAO%"=="3" set LAYOUTS=RELPRO
if "%OPCAO%"=="4" set LAYOUTS=RELVEN
if "%OPCAO%"=="5" set LAYOUTS=VENDAS
if "%OPCAO%"=="6" set LAYOUTS=RELCLI,RELEST,RELPRO,RELVEN,VENDAS

if "%LAYOUTS%"=="" (
    echo Erro: Opcao invalida!
    pause
    exit /b 1
)

REM Se VENDAS, solicita CNPJ Indústria
if "%OPCAO%"=="5" (
    set /p CNPJ_IND="Digite o CNPJ da Industria (sem formatacao): "
    if "%CNPJ_IND%"=="" (
        echo Erro: CNPJ Industria necessario para VENDAS!
        pause
        exit /b 1
    )
)

REM Pergunta se quer validar primeiro
echo.
set /p VALIDAR="Deseja validar antes de gerar? (S/N): "
if /i "%VALIDAR%"=="S" (
    echo.
    echo === VALIDANDO ===
    call .venv\Scripts\activate.bat
    
    if "%OPCAO%"=="5" (
        py engine/excel2neogrid.py --validate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL% --cnpj-ind %CNPJ_IND%
    ) else (
        py engine/excel2neogrid.py --validate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL%
    )
    
    echo.
    set /p CONTINUAR="Validacao OK. Deseja gerar os arquivos? (S/N): "
    if /i not "%CONTINUAR%"=="S" (
        echo Operacao cancelada.
        pause
        exit /b 0
    )
    echo.
)

REM Gera arquivos
echo === GERANDO ARQUIVOS ===
call .venv\Scripts\activate.bat

if "%OPCAO%"=="5" (
    py engine/excel2neogrid.py --generate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL% --cnpj-ind %CNPJ_IND%
) else (
    py engine/excel2neogrid.py --generate --excel "%EXCEL_FILE%" --out "out" --layouts %LAYOUTS% --cnpj-filial %CNPJ_FILIAL%
)

echo.
echo Arquivos gerados na pasta: out\
echo.
pause

