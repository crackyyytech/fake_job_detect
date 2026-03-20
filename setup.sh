#!/bin/bash

# Setup script for Fake Job Detection System (Linux/Mac)

echo "=========================================="
echo "Fake Job Detection System - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Download NLTK data
echo ""
echo "Downloading NLTK data..."
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt'); nltk.download('wordnet')"

# Create directories
echo ""
echo "Creating directories..."
mkdir -p dataset
mkdir -p model
mkdir -p database
mkdir -p static/images

echo ""
echo "=========================================="
echo "Setup completed successfully!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Download dataset from Kaggle"
echo "2. Place CSV in dataset/ folder"
echo "3. Train model: python train_model.py"
echo "4. Run app: python run.py"
echo ""
