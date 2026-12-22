@echo off
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py) || (set PY=python)
start "" http://localhost:8000
%PY% -m http.server 8000 --bind 127.0.0.1
pause
