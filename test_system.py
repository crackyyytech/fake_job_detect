"""
System Test Script
Tests all components of the Fake Job Detection System
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

def test_imports():
    """Test if all required packages can be imported"""
    print("\n1. Testing imports...")
    try:
        import flask
        import pandas
        import numpy
        import sklearn
        import nltk
        import joblib
        print("   ✓ All packages imported successfully")
        return True
    except ImportError as e:
        print(f"   ❌ Import error: {e}")
        return False

def test_preprocessing():
    """Test text preprocessing"""
    print("\n2. Testing preprocessing module...")
    try:
        from preprocess import preprocessor
        
        test_text = "This is a TEST job posting with NUMBERS 123 and emails test@example.com!"
        cleaned = preprocessor.preprocess(test_text)
        
        assert isinstance(cleaned, str), "Output should be string"
        assert len(cleaned) > 0, "Output should not be empty"
        
        # Test scam pattern detection
        scam_text = "Earn money fast! No experience needed! Pay registration fee!"
        patterns = preprocessor.detect_scam_patterns(scam_text)
        assert len(patterns) > 0, "Should detect scam patterns"
        
        print("   ✓ Preprocessing module working correctly")
        return True
    except Exception as e:
        print(f"   ❌ Preprocessing error: {e}")
        return False

def test_model_loading():
    """Test model loading"""
    print("\n3. Testing model loading...")
    try:
        from predict import detector
        
        if not detector.model_loaded:
            print("   ⚠️  Model not loaded (train the model first)")
            return False
        
        print("   ✓ Model loaded successfully")
        return True
    except Exception as e:
        print(f"   ❌ Model loading error: {e}")
        return False

def test_prediction():
    """Test prediction functionality"""
    print("\n4. Testing prediction...")
    try:
        from predict import detector
        
        if not detector.model_loaded:
            print("   ⚠️  Skipping (model not loaded)")
            return False
        
        # Test with legitimate job
        real_job = """
        Software Engineer position at Microsoft.
        Requirements: Bachelor's degree in Computer Science, 5+ years experience.
        Salary: $120,000 - $150,000 per year.
        Benefits: Health insurance, 401k, paid time off.
        """
        
        result = detector.predict(real_job)
        assert 'prediction' in result, "Should return prediction"
        assert 'probability' in result, "Should return probability"
        assert 'risk_level' in result, "Should return risk level"
        
        print(f"   Real job prediction: {result['prediction']} ({result['probability']:.2f}%)")
        
        # Test with fake job
        fake_job = """
        Work from home! Earn $5000 per week!
        No experience needed! Just pay $99 registration fee!
        Contact: quickmoney@gmail.com
        """
        
        result = detector.predict(fake_job)
        print(f"   Fake job prediction: {result['prediction']} ({result['probability']:.2f}%)")
        
        print("   ✓ Prediction working correctly")
        return True
    except Exception as e:
        print(f"   ❌ Prediction error: {e}")
        return False

def test_database():
    """Test database functionality"""
    print("\n5. Testing database...")
    try:
        import sqlite3
        from backend.app import init_database, DATABASE_PATH
        
        # Initialize database
        init_database()
        
        # Check if database exists
        assert os.path.exists(DATABASE_PATH), "Database file should exist"
        
        # Check if table exists
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='scans'")
        result = cursor.fetchone()
        conn.close()
        
        assert result is not None, "Scans table should exist"
        
        print("   ✓ Database working correctly")
        return True
    except Exception as e:
        print(f"   ❌ Database error: {e}")
        return False

def test_api():
    """Test API endpoints"""
    print("\n6. Testing API endpoints...")
    try:
        from backend.app import app
        
        client = app.test_client()
        
        # Test home page
        response = client.get('/')
        assert response.status_code == 200, "Home page should return 200"
        
        # Test health endpoint
        response = client.get('/api/health')
        assert response.status_code == 200, "Health endpoint should return 200"
        data = response.get_json()
        assert 'status' in data, "Should return status"
        
        # Test statistics endpoint
        response = client.get('/api/statistics')
        assert response.status_code == 200, "Statistics endpoint should return 200"
        
        print("   ✓ API endpoints working correctly")
        return True
    except Exception as e:
        print(f"   ❌ API error: {e}")
        return False

def test_static_files():
    """Test if static files exist"""
    print("\n7. Testing static files...")
    try:
        assert os.path.exists('static/css/style.css'), "CSS file should exist"
        assert os.path.exists('static/js/main.js'), "JS file should exist"
        assert os.path.exists('templates/index.html'), "Index template should exist"
        assert os.path.exists('templates/dashboard.html'), "Dashboard template should exist"
        
        print("   ✓ All static files present")
        return True
    except AssertionError as e:
        print(f"   ❌ Static files error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Fake Job Detection System - System Tests")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_preprocessing,
        test_model_loading,
        test_prediction,
        test_database,
        test_api,
        test_static_files
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
            results.append(False)
    
    print("\n" + "=" * 60)
    print("📊 Test Results")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n✅ All tests passed! System is ready to use.")
        print("\nRun the application with:")
        print("   python run.py")
        print("   or")
        print("   python backend/app.py")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        if not results[2]:  # Model loading failed
            print("\n💡 Tip: Train the model first using:")
            print("   jupyter notebook notebooks/training.ipynb")
    
    print("=" * 60)
    
    return passed == total

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
