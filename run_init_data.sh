#!/bin/bash

# Script to run init_data.sql for Supermarket Management System

echo "🚀 Running Supermarket Management System Data Initialization..."

# Check if we're in the right directory
if [ ! -f "init_data.sql" ]; then
    echo "❌ init_data.sql not found in current directory"
    echo "   Please run this script from the project root directory"
    exit 1
fi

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

# Check if MySQL container is running
echo "🔍 Checking MySQL container..."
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
    sleep 15
fi

# Test MySQL connection
echo "🔍 Testing MySQL connection..."
if docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "SELECT 1;" 2>/dev/null; then
    echo "✅ MySQL connection successful"
else
    echo "⏳ MySQL is still starting up, waiting a bit more..."
    sleep 10
    if docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "SELECT 1;" 2>/dev/null; then
        echo "✅ MySQL connection successful"
    else
        echo "❌ MySQL connection failed. Please check Docker container:"
        echo "   docker logs supermarket_mysql"
        exit 1
    fi
fi

# Check if schema exists, if not create it first
echo "🔧 Checking database schema..."
if ! docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "USE supermarket_db; SHOW TABLES;" 2>/dev/null | grep -q "Position"; then
    echo "⚠️  Database schema not found. Creating schema first..."
    
    if [ -f "init_schema.sql" ]; then
        echo "📄 Loading database schema..."
        docker exec -i supermarket_mysql mysql -u supermarket_user -psupermarket_pass supermarket_db < init_schema.sql
        echo "✅ Database schema created"
    else
        echo "❌ init_schema.sql not found. Please create schema first."
        exit 1
    fi
else
    echo "✅ Database schema exists"
fi

# Run the data initialization
echo "📊 Loading sample data..."
echo ""

# Option 1: Use Python script (recommended)
if [ -f "init_database.py" ]; then
    echo "🐍 Using Python script to load data..."
    python init_database.py data
    
    if [ $? -eq 0 ]; then
        echo "✅ Sample data loaded successfully using Python script"
    else
        echo "❌ Python script failed, trying direct SQL method..."
        
        # Option 2: Direct SQL execution
        echo "📄 Loading data directly from SQL file..."
        docker exec -i supermarket_mysql mysql -u supermarket_user -psupermarket_pass supermarket_db < init_data.sql
        
        if [ $? -eq 0 ]; then
            echo "✅ Sample data loaded successfully using direct SQL"
        else
            echo "❌ Both methods failed. Please check the SQL file."
            exit 1
        fi
    fi
else
    # Option 2: Direct SQL execution
    echo "📄 Loading data directly from SQL file..."
    docker exec -i supermarket_mysql mysql -u supermarket_user -psupermarket_pass supermarket_db < init_data.sql
    
    if [ $? -eq 0 ]; then
        echo "✅ Sample data loaded successfully"
    else
        echo "❌ Failed to load sample data. Please check the SQL file."
        exit 1
    fi
fi

# Verify data was loaded
echo ""
echo "🔍 Verifying data was loaded..."
RECORD_COUNT=$(docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "USE supermarket_db; SELECT COUNT(*) FROM Product;" 2>/dev/null | tail -n 1)

if [ "$RECORD_COUNT" -gt 0 ]; then
    echo "✅ Data verification successful: $RECORD_COUNT products found"
    echo ""
    echo "🎉 Sample data initialization completed successfully!"
    echo ""
    echo "📊 You can now:"
    echo "   - Start the FastAPI app: python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
    echo "   - Or run: ./start.sh"
    echo "   - Access the web interface at: http://localhost:8000"
else
    echo "❌ Data verification failed. No products found."
    echo "   Please check the SQL file and try again."
    exit 1
fi
