@echo off
setlocal
title PhoneMIDI - enlace movil / PC
cd /d "%~dp0"

rem 1) Python
where python >nul 2>&1
if errorlevel 1 (
  echo No encuentro Python. Instalalo desde python.org y marca "Add to PATH".
  pause
  exit /b 1
)

rem 2) Firewall: una sola vez, pide permiso de administrador (solo redes privadas y de dominio)
netsh advfirewall firewall show rule name=PhoneMIDI-enlace >nul 2>&1
if errorlevel 1 (
  echo Abriendo los puertos 8080 y 8443 en el firewall ^(se pedira permiso una vez^)...
  powershell -NoProfile -Command "Start-Process netsh -Verb RunAs -Wait -ArgumentList 'advfirewall firewall add rule name=PhoneMIDI-enlace dir=in action=allow protocol=TCP localport=8080,8443 profile=private,domain'"
)

rem 3) Abrir el visor en el navegador y arrancar el servidor
start "" cmd /c "timeout /t 2 >nul & start http://localhost:8080/manos & timeout /t 1 >nul & start http://localhost:8080/viewer"
echo.
echo   Se abren Manos (con opciones EWI / FM-1) y el visor 3D con el codigo QR para el movil.
echo   Deja esta ventana abierta mientras lo uses. Ctrl+C para parar.
echo.
python relay.py
pause
