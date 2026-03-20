#!/usr/bin/env python
"""
Quick start script for Fake Job Detection System
"""

import os
import sys

def check_requirements():
    """Check if all requirements are met"""
    print("Checking requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("Python 3.8 or higher is required")
        return False
    print("Python version OK")
    
    # Check if virtual environment is activated
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("Warning: Virtual environment not activated")
        print("   Recommended: activate virtual environment first")
    
    # Check required packages
    try:
        import flask
        import sklearn
        import nltk
        print("Required packages installed")
    except ImportError as e:
        print(f"Missing package: {e.name}")
        print("Run: pip install -r requirements.txt")
        return False
    
    # Check NLTK data
    try:
        nltk.data.find('corpora/stopwords')
        print("NLTK data available")
    except LookupError:
        print("Downloading NLTK data...")
        nltk.download('stopwords', quiet=True)
        nltk.download('punkt', quiet=True)
        nltk.download('wordnet', quiet=True)
        print("NLTK data downloaded")
    
    # Check model files
    if not os.path.exists('model/model.pkl'):
        print("Model not found")
        print("   Please train the model first:")
        print("   jupyter notebook notebooks/training.ipynb")
        return False
    print("Model files found")
    
    # Check dataset
    if not os.path.exists('dataset/fake_job_postings.csv'):
        print("Dataset not found")
        print("   Download from: https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction")
        print("   Place in: dataset/fake_job_postings.csv")
        print("   (Not required for running the app, only for training)")
    
    return True

def main():
    """Main function"""
    print("=" * 60)
    print("Fake Job Detection System - Quick Start")
    print("=" * 60)
    print()
    
    if not check_requirements():
        print()
        print("Requirements check failed")
        print("   Please fix the issues above and try again")
        sys.exit(1)
    
    print()
    print("=" * 60)
    print("All checks passed!")
    print("=" * 60)
    print()
    print("Starting Flask application...")
    print()
    print("Access the application at:")
    print("   http://localhost:5000")
    print()
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    # Add backend to path and run app
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    from app import app
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    main()
