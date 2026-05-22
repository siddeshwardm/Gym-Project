#!/bin/bash

# Gym Management System - Integrated Setup Script
# This script sets up both frontend and backend for development

set -e

echo "🏋️ Gym Management System - Setup Script"
echo "======================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on macOS or Linux
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
else
    OS="Unknown"
fi

echo -e "${BLUE}Detected OS: $OS${NC}"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"
echo ""

# Check Node.js
if ! command_exists node; then
    echo -e "${YELLOW}❌ Node.js is not installed${NC}"
    echo "Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi
echo -e "${GREEN}✓ Node.js $(node -v)${NC}"

# Check npm
if ! command_exists npm; then
    echo -e "${YELLOW}❌ npm is not installed${NC}"
    echo "Please install npm with Node.js"
    exit 1
fi
echo -e "${GREEN}✓ npm $(npm -v)${NC}"

# Check Python
if ! command_exists python3; then
    echo -e "${YELLOW}❌ Python 3 is not installed${NC}"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi
echo -e "${GREEN}✓ Python $(python3 --version)${NC}"

# Check MongoDB connection (optional)
echo ""
echo -e "${YELLOW}MongoDB Configuration:${NC}"
echo "   - Using local MongoDB: http://localhost:27017"
echo "   - Or use MongoDB Atlas connection string in .env"
echo ""

# Setup Frontend
echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Setting up Frontend (Gym-UI)${NC}"
echo -e "${BLUE}================================${NC}"
echo ""

cd Gym-UI

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}Installing frontend dependencies...${NC}"
    npm install
    echo -e "${GREEN}✓ Frontend dependencies installed${NC}"
else
    echo -e "${GREEN}✓ Frontend dependencies already installed${NC}"
fi

echo ""

# Setup Backend
echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Setting up Backend (Gym-App-Backend)${NC}"
echo -e "${BLUE}================================${NC}"
echo ""

cd ../Gym-App-Backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating Python virtual environment...${NC}"
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
if [[ "$OS" == "macOS" ]] || [[ "$OS" == "Linux" ]]; then
    source venv/bin/activate
else
    source venv/Scripts/activate 2>/dev/null || venv\\Scripts\\activate
fi
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Install Python dependencies
echo -e "${YELLOW}Installing backend dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✓ Backend dependencies installed${NC}"

echo ""

# Environment setup
echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}Environment Configuration${NC}"
echo -e "${BLUE}================================${NC}"
echo ""

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creating .env file from .env.example...${NC}"
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${YELLOW}⚠️  Please update .env with your credentials${NC}"
    fi
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

echo ""

# Setup complete
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}✓ Setup Complete!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""

echo -e "${BLUE}Next steps:${NC}"
echo ""
echo -e "${GREEN}1. Update environment variables:${NC}"
echo "   - Edit Gym-App-Backend/.env with MongoDB connection string"
echo "   - Update CORS_ORIGINS if needed"
echo ""

echo -e "${GREEN}2. Start Backend (Terminal 1):${NC}"
echo "   cd Gym-App-Backend"
if [[ "$OS" == "macOS" ]] || [[ "$OS" == "Linux" ]]; then
    echo "   source venv/bin/activate"
else
    echo "   venv\\Scripts\\activate"
fi
echo "   python run_server.py"
echo ""

echo -e "${GREEN}3. Start Frontend (Terminal 2):${NC}"
echo "   cd Gym-UI"
echo "   npm run dev"
echo ""

echo -e "${GREEN}4. Access the applications:${NC}"
echo "   Frontend: http://localhost:8083"
echo "   Backend: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""

echo -e "${GREEN}5. (Optional) Run with Docker:${NC}"
echo "   docker-compose up --build"
echo ""

echo -e "${BLUE}Documentation:${NC}"
echo "   - Read INTEGRATION_SETUP.md for detailed instructions"
echo "   - Check Gym-UI/README.md for frontend details"
echo "   - Check Gym-App-Backend/README.md for backend details"
echo ""

cd ..
