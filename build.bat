@echo off
setlocal
cd /d "%~dp0"
set "PY=build\desktop-env\Scripts\python.exe"
if not exist "%PY%" (
  uv venv --python 3.14 build\desktop-env
  if errorlevel 1 exit /b 1
)
uv pip sync --python "%PY%" desktop\requirements.txt
if errorlevel 1 exit /b 1
"%PY%" -m PyInstaller --noconfirm desktop\DefensiveIntelligence.spec
if errorlevel 1 exit /b 1
"%PY%" desktop\verify_build.py
if errorlevel 1 exit /b 1
echo Ready: "%CD%\dist\Defensive Intelligence.exe"
