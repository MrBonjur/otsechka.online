@echo off
python -X utf8 "%~dp0server.py"
if errorlevel 1 pause
