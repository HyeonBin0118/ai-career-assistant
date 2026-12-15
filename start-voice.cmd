@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv || goto failed
)
".venv\Scripts\python.exe" -c "import httpx, streamlit, sounddevice, soundfile, edge_tts, openai, sqlalchemy, fastapi, pydantic_settings, bs4, redis, uvicorn, dotenv, requests, numpy" 2>nul
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements-voice.txt || goto failed
)
echo Open http://127.0.0.1:8855
".venv\Scripts\python.exe" run_voice.py
if errorlevel 1 goto failed
exit /b
:failed
pause
exit /b 1
