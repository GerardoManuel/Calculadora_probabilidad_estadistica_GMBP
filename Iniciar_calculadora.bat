@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  start "Calculadora de probabilidad - servidor" cmd /k "cd /d ""%~dp0"" && python web_app.py"
) else (
  start "Calculadora de probabilidad - servidor" cmd /k "cd /d ""%~dp0"" && py web_app.py"
)
timeout /t 2 /nobreak >nul
start "" "http://localhost:8000"
endlocal
