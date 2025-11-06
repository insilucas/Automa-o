@echo off
echo ========================================
echo   Excel para Neogrid - Iniciar App
echo ========================================
echo.

echo [1/2] Iniciando backend...
start "Backend API" cmd /k "cd backend && npm start"

timeout /t 3 /nobreak >nul

echo [2/2] Iniciando frontend...
start "Frontend GUI" cmd /k "cd app && npm run dev"

echo.
echo ========================================
echo   Aplicacao iniciada!
echo.
echo   Backend:  http://localhost:3002
echo   Frontend: http://localhost:3001
echo.
echo   Abra o navegador em: http://localhost:3001
echo ========================================
echo.
pause

