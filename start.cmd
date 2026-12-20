@echo off
cd /d "%~dp0"
python lab.py build || exit /b 1
call ".workbench\start.cmd" %*
