@echo off
echo.
echo ==========================================
echo    Gym Project - Quick Start
echo ==========================================
echo.

REM Start MongoDB if not running
tasklist | findstr /I "mongod.exe" >nul
if %errorlevel% neq 0 (
    echo Starting MongoDB...
    start "MongoDB" mongod --dbpath "C:\data\db"
    timeout /t 3 /nobreak >nul
) else (
    echo MongoDB is already running.
)

echo.
echo Starting Backend (FastAPI)...
start "Backend" cmd /k "cd /d C:\Users\THINKPAD\Documents\GitHub\Gym-Project\Gym-App-Backend && .\venv_py311\Scripts\python.exe run_server.py"

echo Starting Frontend (React + Vite)...
start "Frontend" cmd /k "cd /d C:\Users\THINKPAD\Documents\GitHub\Gym-Project\Gym-UI && npm run dev"

echo.
echo ==========================================
echo    Services Starting...
echo ==========================================
echo.
echo Wait 5 seconds for services to start...
timeout /t 5 /nobreak >nul

echo.
echo Opening application in browser...
start http://localhost:8080

echo.
echo Done! URLs:
echo   Frontend:  http://localhost:8080
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo.
pause

