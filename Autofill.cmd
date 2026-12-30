@echo off
cd /d "%~dp0"
python autofill.py
if errorlevel 1 pause
