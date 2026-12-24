@echo off
cd /d "%~dp0"
if not exist .venv (python -m venv .venv && .venv\Scripts\python -m pip install -r requirements.txt)
start "" http://127.0.0.1:8777
.venv\Scripts\python -X utf8 app.py
