@echo off
REM Setup script for Fake Job Detection System (Windows)

echo ==========================================
echo Fake Job Detection System - Setup
echo ==========================================
echo.

REM Check Python version
echo Checking Python version...
python --version

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo Installing dependencies...
pip install -r requirements.txt

REM Download NLTK data
echo.
echo Downloading NLTK data...
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt'); nltk.download('wordnet')"

REM Create directories
echo.
echo Creating directories...
if not exist "dataset" mkdir dataset
if not exist "model" mkdir model
if not exist "database" mkdir database
if not exist "static\images" mkdir static\images

echo.
echo ==========================================
echo Setup completed successfully!
echo ==========================================
echo.
echo Next steps:
echo 1. Download dataset from Kaggle
echo 2. Place CSV in dataset\ folder
echo 3. Train model: python train_model.py
echo 4. Run app: python run.py
echo.
pause
