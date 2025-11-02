#!/bin/bash

# Supermarket Management System Dependencies Installation Script

echo "📥 Installing Supermarket Management System dependencies..."

# Check if conda is available
if command -v conda &> /dev/null; then
    echo "✅ Conda detected"
    
    # Check if we're in a conda environment
    if [ ! -z "$CONDA_DEFAULT_ENV" ]; then
        echo "✅ Currently in conda environment: $CONDA_DEFAULT_ENV"
    else
        echo "⚠️  Not in a conda environment. Please activate your conda environment first:"
        echo "   conda activate <your-env-name>"
        echo "   Then run this script again."
        exit 1
    fi
else
    echo "⚠️  Conda not found. Please install conda or activate your conda environment first."
    exit 1
fi

# Upgrade pip
echo "📥 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install -e .

echo "✅ Dependencies installation completed!"
echo ""
echo "You can now run: ./start.sh"
