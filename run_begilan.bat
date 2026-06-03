@echo off
title BegiLan - Clinical HMI
echo ====================================================
echo Iniciando Motor BegiLan (Fase 5 - PySide6)
echo Por favor, espera mientras se carga la interfaz...
echo ====================================================

:: Cambiar al directorio donde está el .bat automáticamente
cd /d "%~dp0"

:: Ejecutar usando el entorno virtual específico y capturar cualquier error si la ventana se cierra
src\backend\venv310\Scripts\python.exe src\backend\main.py

echo.
echo El programa ha terminado.
pause
