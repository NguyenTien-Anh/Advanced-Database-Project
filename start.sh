#!/bin/bash

# Supermarket Management System - Simple Startup Script

echo "🚀 Starting Supermarket Management System..."

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "❌ Conda not found. Please install conda first."
    exit 1
fi

# Auto-activate conda environment
echo "🔧 Activating conda environment 'supermarket'..."
source $(conda info --base)/etc/profile.d/conda.sh
conda activate supermarket

if [ -z "$CONDA_DEFAULT_ENV" ]; then
    echo "❌ Failed to activate conda environment 'supermarket'"
    echo "   Please create the environment first:"
    echo "   conda create -n supermarket python=3.11"
    exit 1
fi

echo "✅ Conda environment activated: $CONDA_DEFAULT_ENV"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file for local development..."
    cat > .env << EOF
# Database Configuration (Local with Docker)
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
else
    echo "✅ .env file already exists"
fi

# Check and start MySQL Docker container
echo "🔍 Checking MySQL Docker container..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Check if MySQL container exists and is running
if ! docker ps | grep -q "supermarket_mysql"; then
    echo "⚠️  MySQL container not running. Starting MySQL container..."
    
    # Stop and remove existing container if exists
    docker stop supermarket_mysql 2>/dev/null
    docker rm supermarket_mysql 2>/dev/null
    
    # Start MySQL container
    docker run -d \
        --name supermarket_mysql \
        -e MYSQL_ROOT_PASSWORD=password \
        -e MYSQL_DATABASE=supermarket_db \
        -e MYSQL_USER=supermarket_user \
        -e MYSQL_PASSWORD=supermarket_pass \
        -p 3306:3306 \
        mysql:8.0
    
    echo "⏳ Waiting for MySQL to be ready..."
    sleep 10
fi

# Test MySQL connection
echo "🔍 Testing MySQL connection..."
if docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "SELECT 1;" 2>/dev/null; then
    echo "✅ MySQL connection successful"
else
    echo "⏳ MySQL is still starting up, waiting a bit more..."
    sleep 5
    if docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "SELECT 1;" 2>/dev/null; then
        echo "✅ MySQL connection successful"
    else
        echo "❌ MySQL connection failed. Please check Docker container:"
        echo "   docker logs supermarket_mysql"
        exit 1
    fi
fi

# Initialize database schema and data
echo "🔧 Initializing database schema and sample data..."
python init_database.py all

if [ $? -eq 0 ]; then
    echo "✅ Database initialization completed"
else
    echo "❌ Database initialization failed"
    exit 1
fi

# Start FastAPI application
echo "🚀 Starting FastAPI application..."
echo ""
echo "🌐 Web Interface: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/api/docs"
echo "📊 Dashboard: http://localhost:8000/dashboard"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Run the FastAPI application
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
