#!/bin/bash

# Supermarket Management System Setup Script

echo "🔧 Setting up Supermarket Management System for local development..."

# Check if Python 3.11+ is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "❌ Python $REQUIRED_VERSION or higher is required. Current version: $PYTHON_VERSION"
    exit 1
fi

echo "✅ Python $PYTHON_VERSION detected"

# Check if MySQL is installed
if ! command -v mysql &> /dev/null; then
    echo "❌ MySQL is not installed. Please install MySQL first."
    echo ""
    echo "Installation instructions:"
    echo "  macOS: brew install mysql"
    echo "  Ubuntu/Debian: sudo apt-get install mysql-server"
    echo "  CentOS/RHEL: sudo yum install mysql-server"
    echo ""
    echo "After installation, start MySQL service:"
    echo "  macOS: brew services start mysql"
    echo "  Linux: sudo systemctl start mysql"
    exit 1
fi

echo "✅ MySQL is installed"

# Check if conda is available
if command -v conda &> /dev/null; then
    echo "✅ Conda detected"
    
    # Check if we're in a conda environment
    if [ ! -z "$CONDA_DEFAULT_ENV" ]; then
        echo "✅ Currently in conda environment: $CONDA_DEFAULT_ENV"
    else
        echo "⚠️  Not in a conda environment. Please create and activate a conda environment first:"
        echo ""
        echo "   # Create new conda environment"
        echo "   conda create -n supermarket python=3.11"
        echo "   conda activate supermarket"
        echo ""
        echo "   # Then run this script again"
        echo "   ./setup.sh"
        exit 1
    fi
else
    echo "⚠️  Conda not found. Please install conda first:"
    echo "   https://docs.conda.io/en/latest/miniconda.html"
    exit 1
fi

# Check if dependencies are already installed
echo "🔍 Checking if dependencies are already installed..."
if python -c "import fastapi, uvicorn, aiomysql, pymysql" 2>/dev/null; then
    echo "✅ Dependencies are already installed"
    echo "   You can run: ./start.sh"
else
    echo "📥 Installing Python dependencies..."
    pip install --upgrade pip
    pip install -e .
    echo "✅ Dependencies installed successfully"
fi

# Create .env file
echo "📝 Creating .env file..."
cat > .env << EOF
# Database Configuration (Local)
DB_HOST=localhost
DB_PORT=3306
DB_USER=supermarket_user
DB_PASSWORD=supermarket_pass
DB_NAME=supermarket_db

# Security
SECRET_KEY=supermarket-secret-key-2024
DEBUG=True

# Application
APP_NAME=Supermarket Management System
APP_VERSION=1.0.0

# Database Connection Pool
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
EOF

echo "✅ .env file created"

# Database setup instructions
echo ""
echo "🗄️  Database Setup Required:"
echo ""
echo "Please run the following commands to set up your MySQL database:"
echo ""
echo "1. Start MySQL service:"
echo "   macOS: brew services start mysql"
echo "   Linux: sudo systemctl start mysql"
echo ""
echo "2. Connect to MySQL as root:"
echo "   mysql -u root -p"
echo ""
echo "3. Run these SQL commands:"
echo "   CREATE DATABASE IF NOT EXISTS supermarket_db;"
echo "   CREATE USER IF NOT EXISTS 'supermarket_user'@'localhost' IDENTIFIED BY 'supermarket_pass';"
echo "   GRANT ALL PRIVILEGES ON supermarket_db.* TO 'supermarket_user'@'localhost';"
echo "   FLUSH PRIVILEGES;"
echo "   EXIT;"
echo ""
echo "4. Then run: ./start.sh"
echo ""
echo "✅ Setup completed! Follow the database setup instructions above."
