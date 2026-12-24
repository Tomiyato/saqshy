@echo off
chcp 65001 >nul
cd /d "%~dp0.."
set PY=.venv\Scripts\python
if not exist .venv set PY=python
%PY% -X utf8 examples\agent.py %*
pause
