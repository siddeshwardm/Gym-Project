@echo off
REM Gym Management System - Integrated Setup Script (Windows)
REM This script sets up both frontend and backend for development

echo.
echo 🏋️ Gym Management System - Setup Script
echo ======================================
echo.

REM Check prerequisites
echo Checking prerequisites...
echo.

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js is not installed
    echo Please install Node.js 18+ from https://nodejs.org/
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
echo ✓ Node.js %NODE_VERSION%

REM Check npm
npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ npm is not installed
    echo Please install npm with Node.js
    exit /b 1
)
for /f "tokens=*" %%i in ('npm --version') do set NPM_VERSION=%%i
echo ✓ npm %NPM_VERSION%

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    python3 --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo ❌ Python 3 is not installed
        echo Please install Python 3.8+ from https://www.python.org/
        exit /b 1
    )
    set PYTHON=python3
) else (
    set PYTHON=python
)
echo ✓ Python version:
%PYTHON% --version

echo.
echo MongoDB Configuration:
echo    - Using local MongoDB: http://localhost:27017
echo    - Or use MongoDB Atlas connection string in .env
echo.

REM Setup Frontend
echo ================================
echo Setting up Frontend (Gym-UI)
echo ================================
echo.

cd Gym-UI

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
    echo ✓ Frontend dependencies installed
) else (
    echo ✓ Frontend dependencies already installed
)

echo.

REM Setup Backend
echo ================================
echo Setting up Backend (Gym-App-Backend)
echo ================================
echo.

cd ..\Gym-App-Backend

if not exist "venv" (
    echo Creating Python virtual environment...
    call %PYTHON% -m venv venv
    echo ✓ Virtual environment created
) else (
    echo ✓ Virtual environment already exists
)

if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
    echo ✓ Virtual environment activated

    echo Installing backend dependencies...
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo.
        echo ❌ Failed to install backend dependencies.
        echo 💡 HINT: If you see 'pydantic-core' build errors, try upgrading your libraries:
        echo    pip install --upgrade fastapi pydantic pydantic-settings
    ) else (
        echo ✓ Backend dependencies installed
    )
)

echo.

REM Environment setup
echo ================================
echo Environment Configuration
echo ================================
echo.

if not exist ".env" (
    echo Creating .env file from .env.example...
    if exist ".env.example" (
        copy .env.example .env
        echo ⚠️  Please update .env with your credentials
    )
) else (
    echo ✓ .env file already exists
)

echo.

REM Setup complete
echo ================================
echo ✓ Setup Complete!
echo ================================
echo.

echo Next steps:
echo.
echo 1. Update environment variables:
echo    - Edit Gym-App-Backend\.env with MongoDB connection string
echo    - Update CORS_ORIGINS if needed
echo.

echo 2. Start Backend (Terminal 1):
echo    cd Gym-App-Backend
echo    venv\Scripts\activate.bat
echo    python run_server.py
echo.

echo 3. Start Frontend (Terminal 2):
echo    cd Gym-UI
echo    npm run dev
echo.

echo 4. Access the applications:
echo    Frontend: http://localhost:8080
echo    Backend: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo.

echo 5. (Optional) Run with Docker:
echo    docker-compose up --build
echo.

echo Documentation:
echo    - Read INTEGRATION_SETUP.md for detailed instructions
echo    - Check Gym-UI/README.md for frontend details
echo    - Check Gym-App-Backend/README.md for backend details
echo.

cd ..

pause
