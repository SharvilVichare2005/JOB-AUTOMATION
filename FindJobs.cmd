@echo off
cd /d "%~dp0"
python finder.py "D:\B.Tech\Sharvil_AIML.pdf" --open
if errorlevel 1 pause
