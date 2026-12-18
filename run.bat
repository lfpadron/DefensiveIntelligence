
@echo off
setlocal
cd /d "%~dp0"

REM Crear entorno virtual si no existe
if not exist ".venv\Scripts\python.exe" (

    where py >nul 2>&1
    if not errorlevel 1 (
        py -3 -m venv .venv
    ) else (
        where python >nul 2>&1
        if not errorlevel 1 (
            python -m venv .venv
        ) else (
            echo ERROR: Python no esta disponible.
            echo Instale Python 3.12 o superior.
            pause
            exit /b 1
        )
    )

    if errorlevel 1 exit /b 1
)

REM Verificar version de Python
".venv\Scripts\python.exe" -c "import sys; sys.exit('Python 3.12+ is required') if sys.version_info < (3, 12) else None"
if errorlevel 1 exit /b 1

REM Verificar disponibilidad de pip
".venv\Scripts\python.exe" -m pip --version >nul 2>&1
if errorlevel 1 (
    ".venv\Scripts\python.exe" -m ensurepip --upgrade
    if errorlevel 1 exit /b 1
)

REM Instalar dependencias
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 exit /b 1

REM Iniciar aplicacion
".venv\Scripts\python.exe" -m streamlit run app.py
