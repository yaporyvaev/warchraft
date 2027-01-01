@echo off
cd /d "%~dp0"
setlocal
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%runtime%" (
    "%runtime%" serve.py
) else (
    python serve.py
)
if errorlevel 1 pause
