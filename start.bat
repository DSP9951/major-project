@echo off
title VoiceBridge AI Launcher
echo ==========================================
echo    🎙️  VoiceBridge AI - Starting Services
echo ==========================================

:: Start Backend in a new window
echo [1/2] Starting Backend API...
echo (Cleaning up existing services...)
taskkill /F /IM python.exe /T /FI "WINDOWTITLE ne VoiceBridge Launcher" > nul 2>&1
echo (It may take up to 60 seconds to load AI models)
start "VoiceBridge BACKEND" ".venv\Scripts\python.exe" run.py

:: Start Frontend in a new window
echo [2/2] Starting Frontend UI Server...
start "VoiceBridge FRONTEND" cmd /c "cd frontend && ..\.venv\Scripts\python.exe -m http.server 8080"


echo.
echo ⏳ Waiting for services to initialize...
echo (ASR and Translation models are loading. This can take 1-2 minutes)
echo.

:: Open Browser
echo 🚀 Launching Browser...
start http://localhost:8080

echo.
echo ✅ Project is running!
echo ------------------------------------------
echo Backend: http://127.0.0.1:5000
echo Frontend: http://localhost:8080
echo.
echo IMPORTANT: 
echo 1. Keep the 'VoiceBridge BACKEND' window open. 
echo 2. The first request may be slow while models warm up.
echo 3. The status indicator will turn green once ready.
echo ------------------------------------------
pause
