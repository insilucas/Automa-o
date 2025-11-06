@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   🚀 SUBIR PROJETO PARA O GITHUB
echo ========================================
echo.

REM Verificar se Git está instalado
where git >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Git não está instalado!
    echo.
    echo 📥 Baixe em: https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

echo ✅ Git encontrado!
echo.

REM Verificar se já é um repositório Git
if not exist ".git" (
    echo 📦 Inicializando repositório Git...
    git init
    echo.
)

REM Verificar status
echo 📋 Verificando arquivos...
git status --short
echo.

REM Perguntar se deseja adicionar todos os arquivos
set /p ADD_ALL="Deseja adicionar todos os arquivos? (S/N): "
if /i "%ADD_ALL%"=="S" (
    echo.
    echo ➕ Adicionando arquivos...
    git add .
    echo ✅ Arquivos adicionados!
    echo.
    
    REM Perguntar mensagem do commit
    set /p COMMIT_MSG="Digite a mensagem do commit (ou Enter para padrão): "
    if "%COMMIT_MSG%"=="" (
        set COMMIT_MSG=🎉 Versão inicial: Aplicação Desktop Excel para Neogrid
    )
    
    echo.
    echo 💾 Fazendo commit...
    git commit -m "%COMMIT_MSG%"
    echo.
    
    REM Verificar se já tem remote
    git remote get-url origin >nul 2>&1
    if %errorlevel% neq 0 (
        echo.
        echo 🌐 Configurar repositório remoto:
        echo.
        set /p GITHUB_URL="Digite a URL do repositório GitHub (ex: https://github.com/USUARIO/repositorio.git): "
        if not "%GITHUB_URL%"=="" (
            git remote add origin "%GITHUB_URL%"
            echo ✅ Repositório remoto configurado!
            echo.
        )
    )
    
    REM Renomear branch para main (se necessário)
    git branch --show-current | findstr /C:"main" >nul
    if %errorlevel% neq 0 (
        git branch -M main
    )
    
    REM Perguntar se deseja fazer push
    echo.
    set /p DO_PUSH="Deseja fazer push para o GitHub? (S/N): "
    if /i "%DO_PUSH%"=="S" (
        echo.
        echo 📤 Fazendo push...
        git push -u origin main
        echo.
        echo ✅ Push concluído!
    ) else (
        echo.
        echo ℹ️  Para fazer push manualmente, execute:
        echo    git push -u origin main
    )
) else (
    echo.
    echo ℹ️  Para adicionar arquivos manualmente:
    echo    git add .
    echo    git commit -m "Sua mensagem"
    echo    git push -u origin main
)

echo.
echo ========================================
echo   ✅ Processo concluído!
echo ========================================
echo.
echo 📖 Consulte GUIA_GITHUB.md para mais detalhes
echo.
pause

