#!/bin/bash
# AsunAI OS - Local Development Setup Script
# Location: scripts/setup.sh

set -e

echo "🚀 Setting up AsunAI OS development environment..."

# Colors
RESET='\033[0m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'

echo -e "${BLUE}=================================================${RESET}"
echo -e "${BLUE}  AsunAI OS - Development Environment Setup${RESET}"
echo -e "${BLUE}=================================================${RESET}"

# Check Python
echo -e "\n${YELLOW}Checking Python installation...${RESET}"
if ! command -v python3.13 &> /dev/null; then
    echo -e "${YELLOW}Python 3.13 not found. Installing via pyenv...${RESET}"
    if command -v pyenv &> /dev/null; then
        pyenv install 3.13.0
        pyenv local 3.13.0
    else
        echo "❌ Please install Python 3.13 manually"
        exit 1
    fi
else
    echo -e "${GREEN}✓ Python 3.13 found${RESET}"
fi

# Check Node.js
echo -e "\n${YELLOW}Checking Node.js installation...${RESET}"
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
else
    NODE_VERSION=$(node -v)
    echo -e "${GREEN}✓ Node.js $NODE_VERSION found${RESET}"
fi

# Check Docker
echo -e "\n${YELLOW}Checking Docker installation...${RESET}"
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
else
    DOCKER_VERSION=$(docker --version)
    echo -e "${GREEN}✓ $DOCKER_VERSION found${RESET}"
fi

# Create Python virtual environment
echo -e "\n${YELLOW}Setting up Python virtual environment...${RESET}"
if [ ! -d "venv" ]; then
    python3.13 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${RESET}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${RESET}"
fi

# Activate virtual environment
echo -e "\n${YELLOW}Activating virtual environment...${RESET}"
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment activated${RESET}"

# Upgrade pip
echo -e "\n${YELLOW}Upgrading pip...${RESET}"
pip install --upgrade pip setuptools wheel > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${RESET}"

# Install Poetry
echo -e "\n${YELLOW}Checking Poetry installation...${RESET}"
if ! command -v poetry &> /dev/null; then
    echo -e "${YELLOW}Installing Poetry...${RESET}"
    curl -sSL https://install.python-poetry.org | python3 > /dev/null
    export PATH="$HOME/.local/bin:$PATH"
    echo -e "${GREEN}✓ Poetry installed${RESET}"
else
    echo -e "${GREEN}✓ Poetry already installed${RESET}"
fi

# Install pnpm
echo -e "\n${YELLOW}Checking pnpm installation...${RESET}"
if ! command -v pnpm &> /dev/null; then
    echo -e "${YELLOW}Installing pnpm...${RESET}"
    npm install -g pnpm > /dev/null 2>&1
    echo -e "${GREEN}✓ pnpm installed${RESET}"
else
    PNPM_VERSION=$(pnpm -v)
    echo -e "${GREEN}✓ pnpm $PNPM_VERSION found${RESET}"
fi

# Install pre-commit
echo -e "\n${YELLOW}Installing pre-commit...${RESET}"
pip install pre-commit > /dev/null 2>&1
echo -e "${GREEN}✓ pre-commit installed${RESET}"

# Setup pre-commit hooks
echo -e "\n${YELLOW}Setting up git hooks...${RESET}"
pre-commit install > /dev/null 2>&1
echo -e "${GREEN}✓ Git hooks configured${RESET}"

# Copy environment files
echo -e "\n${YELLOW}Setting up environment files...${RESET}"
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo -e "${GREEN}✓ .env created from .env.example${RESET}"
        echo -e "${YELLOW}⚠️  Please update .env with your configuration${RESET}"
    fi
fi

# Create Docker networks (if Docker is running)
echo -e "\n${YELLOW}Setting up Docker networks...${RESET}"
if docker network inspect asunai-network > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Docker network 'asunai-network' already exists${RESET}"
else
    docker network create asunai-network > /dev/null 2>&1
    echo -e "${GREEN}✓ Docker network 'asunai-network' created${RESET}"
fi

echo -e "\n${GREEN}=================================================${RESET}"
echo -e "${GREEN}✓ Setup completed successfully!${RESET}"
echo -e "${GREEN}=================================================${RESET}"

echo -e "\n${BLUE}Next steps:${RESET}"
echo "1. Update .env with your configuration"
echo "2. Run 'make install' to install all dependencies"
echo "3. Run 'make docker-up' to start Docker services"
echo "4. Run 'make migrate' to set up the database"
echo "5. Run 'make dev' to start development servers"

echo -e "\n${BLUE}Documentation:${RESET}"
echo "- Development guide: docs/DEVELOPMENT.md"
echo "- API documentation: docs/API.md"
echo "- Architecture: docs/ARCHITECTURE.md"

echo ""
