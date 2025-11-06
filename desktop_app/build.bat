@echo off
echo Construindo executavel ExcelParaNeogrid.exe...
echo.

REM Ativa venv se existir
if exist "..\venv\Scripts\activate.bat" (
    call ..\venv\Scripts\activate.bat
)

REM Instala dependencias se necessario
pip install -r requirements.txt

REM Executa PyInstaller
python build.py

pause

