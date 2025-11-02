#!/bin/bash

# Script to run func_and_procedure.sql for Supermarket Management System

echo "🚀 Running Supermarket Management System Functions & Procedures..."

# Check if we're in the right directory
if [ ! -f "func_and_procedure.sql" ]; then
    echo "❌ func_and_procedure.sql not found in current directory"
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
    echo "❌ MySQL container not running. Please start the database first:"
    echo "   ./start.sh"
    exit 1
fi

# Test MySQL connection
echo "🔍 Testing MySQL connection..."
if docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "SELECT 1;" 2>/dev/null; then
    echo "✅ MySQL connection successful"
else
    echo "❌ MySQL connection failed. Please check Docker container:"
    echo "   docker logs supermarket_mysql"
    exit 1
fi

# Check if database exists
echo "🔧 Checking database..."
if ! docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "USE supermarket_db; SHOW TABLES;" 2>/dev/null | grep -q "Position"; then
    echo "❌ Database schema not found. Please run init_data first:"
    echo "   ./run_init_data.sh"
    exit 1
else
    echo "✅ Database exists"
fi

# Run the functions and procedures
echo "📊 Loading functions and procedures..."
echo ""

# Enable function creation using root user
echo "🔧 Enabling function creation..."
docker exec supermarket_mysql mysql -u root -ppassword -e "SET GLOBAL log_bin_trust_function_creators = 1;"

echo "📄 Loading functions and procedures from SQL file..."
docker exec -i supermarket_mysql mysql -u root -ppassword supermarket_db < func_and_procedure.sql

if [ $? -eq 0 ]; then
    echo "✅ Functions and procedures loaded successfully"
else
    echo "❌ Failed to load functions and procedures. Please check the SQL file."
    exit 1
fi

# Verify functions and procedures were created
echo ""
echo "🔍 Verifying functions and procedures were created..."
FUNCTION_COUNT=$(docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "USE supermarket_db; SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_TYPE = 'FUNCTION' AND ROUTINE_SCHEMA = 'supermarket_db';" 2>/dev/null | tail -n 1)
PROCEDURE_COUNT=$(docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e "USE supermarket_db; SELECT COUNT(*) FROM information_schema.ROUTINES WHERE ROUTINE_TYPE = 'PROCEDURE' AND ROUTINE_SCHEMA = 'supermarket_db';" 2>/dev/null | tail -n 1)

echo "✅ Functions created: $FUNCTION_COUNT"
echo "✅ Procedures created: $PROCEDURE_COUNT"

if [ "$FUNCTION_COUNT" -gt 0 ] || [ "$PROCEDURE_COUNT" -gt 0 ]; then
    echo ""
    echo "🎉 Functions and procedures initialization completed successfully!"
    echo ""
    echo "📊 You can now:"
    echo "   - Use the stored procedures and functions in your application"
    echo "   - Test them with: docker exec supermarket_mysql mysql -u supermarket_user -psupermarket_pass -e \"USE supermarket_db; CALL sp_restock_alerts();\""
    echo "   - Start the FastAPI app: ./start.sh"
    echo "   - Access the web interface at: http://localhost:8000"
else
    echo "❌ No functions or procedures were created. Please check the SQL file."
    exit 1
fi
