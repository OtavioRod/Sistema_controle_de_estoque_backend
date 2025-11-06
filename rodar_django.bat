@echo off
setlocal enabledelayedexpansion
title Servidor Django - Controle de Estoque
color 0A

echo.
echo =====================================
echo    INICIANDO SERVIDOR DJANGO
echo =====================================

REM Detecta o diretório base (onde está este .bat)
set BASE_DIR=%~dp0
cd /d "%BASE_DIR%"

REM Verifica se o ambiente virtual existe
if not exist "%BASE_DIR%\.venv" (
    echo [x] Ambiente virtual .venv nao encontrado!
    echo [i] Criando ambiente virtual...
    python -m venv .venv
)

REM Ativa o ambiente virtual
call "%BASE_DIR%\.venv\Scripts\activate.bat"
if errorlevel 1 (
    echo [x] Falha ao ativar o ambiente virtual.
    pause
    exit /b
)

REM Instala Django se nao estiver instalado
python -c "import django" >nul 2>&1
if errorlevel 1 (
    echo [i] Instalando Django...
    pip install django >nul
)

REM Caminho do manage.py
set PROJECT_DIR=%BASE_DIR%\controle_estoque
if not exist "%PROJECT_DIR%\manage.py" (
    echo [x] manage.py nao encontrado em "%PROJECT_DIR%"
    pause
    exit /b
)

REM Libera porta 8000 (mata processos antigos)
echo.
echo === LIBERANDO PORTA 8000 ===
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    echo Finalizando processo PID %%a...
    taskkill /F /PID %%a >nul 2>&1
)
echo [✓] Porta 8000 liberada.

echo.
echo === INICIANDO SERVIDOR DJANGO ===
cd /d "%PROJECT_DIR%"
python manage.py runserver 127.0.0.1:8000

echo.
echo =====================================
echo Servidor finalizado.
pause
