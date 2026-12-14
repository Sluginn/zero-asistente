@echo off
REM Arranca Zero usando el Python del venv de prueba1. No hace falta abrir VS Code.
cd /d "%~dp0"
"%~dp0..\prueba1\.venv\Scripts\python.exe" zero_prueba2.py
pause