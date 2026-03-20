"""
Test the API endpoints
"""
import requests
import json

BASE_URL = "http://localhost:5000"

print("=" * 60)
print("🧪 Testing Fake Job Detection API")
print("=" * 60)

# Test 1: Health Check
print("\n1. Testing Health Endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")
except Exception as e:
    print(f"   Error: {e}")

# Test 2: Real Job
print("\n2. Testing Real Job Detection...")
real_job = {
    "job_text": """
    Software Engineer at Microsoft
    Location: Seattle, WA
    Salary: $120,000 - $150,000
    Requirements: Bachelor's degree in Computer Science, 5+ years Python experience
    Benefits: Health insurance, 401k, paid time off, stock options
    Apply at careers.microsoft.com
    """
}
try:
    response = requests.post(f"{BASE_URL}/api/predict", json=real_job)
    result = response.json()
    print(f"   Prediction: {result.get('prediction')}")
    print(f"   Probability: {result.get('probability')}%")
    print(f"   Risk Level: {result.get('risk_level')}")
except Exception as e:
    print(f"   Error: {e}")

# Test 3: Fake Job
print("\n3. Testing Fake Job Detection...")
fake_job = {
    "job_text": """
    URGENT! Work from home opportunity!
    Earn $5000 per week guaranteed!
    No experience or qualifications needed!
    Just pay $99 registration fee to get started!
    Limited spots available - ACT NOW!
    Contact: easymoney@gmail.com
    """
}
try:
    response = requests.post(f"{BASE_URL}/api/predict", json=fake_job)
    result = response.json()
    print(f"   Prediction: {result.get('prediction')}")
    print(f"   Probability: {result.get('probability')}%")
    print(f"   Risk Level: {result.get('risk_level')}")
    print(f"   Suspicious Keywords: {result.get('suspicious_keywords')}")
except Exception as e:
    print(f"   Error: {e}")

# Test 4: Statistics
print("\n4. Testing Statistics Endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/statistics")
    stats = response.json()
    print(f"   Total Scans: {stats.get('total_scans')}")
    print(f"   Fake Jobs: {stats.get('fake_jobs')}")
    print(f"   Real Jobs: {stats.get('real_jobs')}")
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "=" * 60)
print("✅ API Testing Complete!")
print("=" * 60)
print("\n🌐 Open in browser: http://localhost:5000")
