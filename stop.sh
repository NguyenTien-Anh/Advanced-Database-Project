#!/bin/bash

# Supermarket Management System Stop Script

echo "🛑 Stopping Supermarket Management System..."

# Find and kill the FastAPI process
FASTAPI_PID=$(pgrep -f "uvicorn app.main:app")

if [ ! -z "$FASTAPI_PID" ]; then
    echo "🔍 Found FastAPI process (PID: $FASTAPI_PID)"
    kill $FASTAPI_PID
    echo "✅ FastAPI application stopped"
else
    echo "ℹ️  No FastAPI process found running"
fi

# Stop MySQL Docker container
if docker ps | grep -q "supermarket_mysql"; then
    echo "🛑 Stopping MySQL Docker container..."
    docker stop supermarket_mysql
    echo "✅ MySQL container stopped"
else
    echo "ℹ️  MySQL container not running"
fi

# Show conda environment info
if [ ! -z "$CONDA_DEFAULT_ENV" ]; then
    echo "ℹ️  Currently in conda environment: $CONDA_DEFAULT_ENV"
    echo "   To deactivate, run: conda deactivate"
fi

echo "✅ System stopped successfully!"
echo ""
echo "To start the system again, run: ./start.sh"
