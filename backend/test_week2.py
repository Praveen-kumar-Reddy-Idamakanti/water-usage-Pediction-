"""
Week 2 Features Test Script
Tests all new endpoints with database integration
"""

import requests
import json
import time
import uuid

# API base URL
BASE_URL = "http://localhost:8000"

def test_route(endpoint, method="GET", data=None):
    """Test a specific route"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        print(f"\n{'='*60}")
        print(f"Testing: {method} {endpoint}")
        print(f"Status Code: {response.status_code}")
        
        try:
            response_data = response.json()
            print(f"Response:")
            print(json.dumps(response_data, indent=2))
        except:
            print(f"Response: {response.text}")
        
        print(f"{'='*60}")
        
        return response.status_code == 200
        
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Could not connect to {url}")
        print("Make sure the server is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False

def test_week2_features():
    """Test all Week 2 features"""
    print("🚀 Testing Week 2 Features - Database Integration")
    print("Make sure the server is running on http://localhost:8000")
    
    success_count = 0
    total_tests = 0
    
    # Test 1: Basic endpoints (should still work)
    print("\n📍 Test 1: Basic Endpoints")
    if test_route("/"):
        success_count += 1
    total_tests += 1
    
    if test_route("/health"):
        success_count += 1
    total_tests += 1
    
    # Test 2: Models endpoints
    print("\n📍 Test 2: Models Management")
    if test_route("/api/v1/predictions/models"):
        success_count += 1
    total_tests += 1
    
    if test_route("/api/v1/predictions/models/ridge"):
        success_count += 1
    total_tests += 1
    
    # Test 3: Single prediction with database
    print("\n📍 Test 3: Single Prediction (with database)")
    prediction_data = {
        "features": {
            "TOTAL": 150.5,
            "Class_StFaucet": 25.3,
            "Class_StToilet": 45.7,
            "Class_StShower": 78.2,
            "usage_std": 15.2,
            "max_appliance_usage": 78.2,
            "anomaly_label": 0,
            "is_anomaly": 0
        },
        "model_type": "ridge"
    }
    
    if test_route("/api/v1/predictions/single", "POST", prediction_data):
        success_count += 1
    total_tests += 1
    
    # Test 4: Batch prediction
    print("\n📍 Test 4: Batch Prediction")
    batch_data = {
        "records": [
            {
                "record_id": "test_1",
                "features": {
                    "TOTAL": 120.0,
                    "Class_StFaucet": 20.0,
                    "Class_StToilet": 40.0,
                    "anomaly_label": 0
                }
            },
            {
                "record_id": "test_2", 
                "features": {
                    "TOTAL": 180.0,
                    "Class_StFaucet": 30.0,
                    "Class_StToilet": 50.0,
                    "anomaly_label": 0
                }
            }
        ],
        "model_type": "ridge"
    }
    
    if test_route("/api/v1/predictions/batch", "POST", batch_data):
        success_count += 1
    total_tests += 1
    
    # Test 5: Data validation
    print("\n📍 Test 5: Data Validation")
    validation_data = {
        "features": {
            "TOTAL": 150.5,
            "Class_StFaucet": 25.3,
            "Class_StToilet": 45.7
        },
        "validation_level": "basic"
    }
    
    if test_route("/api/v1/predictions/validate", "POST", validation_data):
        success_count += 1
    total_tests += 1
    
    # Test 6: Sample features
    print("\n📍 Test 6: Sample Features")
    if test_route("/api/v1/predictions/sample-features"):
        success_count += 1
    total_tests += 1
    
    # Test 7: Prediction history
    print("\n📍 Test 7: Prediction History")
    if test_route("/api/v1/predictions/history"):
        success_count += 1
    total_tests += 1
    
    # Test 8: Analytics endpoints
    print("\n📍 Test 8: Analytics - Performance")
    if test_route("/api/v1/analytics/performance"):
        success_count += 1
    total_tests += 1
    
    print("\n📍 Test 9: Analytics - Usage")
    if test_route("/api/v1/analytics/usage"):
        success_count += 1
    total_tests += 1
    
    print("\n📍 Test 10: Analytics - Models Summary")
    if test_route("/api/v1/analytics/models/summary"):
        success_count += 1
    total_tests += 1
    
    print("\n📍 Test 11: Analytics - Dashboard")
    if test_route("/api/v1/analytics/dashboard"):
        success_count += 1
    total_tests += 1
    
    # Summary
    print(f"\n{'='*60}")
    print(f"🎉 Week 2 Testing Complete!")
    print(f"✅ Successful Tests: {success_count}/{total_tests}")
    print(f"📊 Success Rate: {(success_count/total_tests)*100:.1f}%")
    
    if success_count == total_tests:
        print("🎉 All tests passed! Week 2 features are working perfectly!")
    else:
        print("⚠️  Some tests failed. Check the server logs for details.")
    
    print(f"\n💡 Available Endpoints:")
    print("- Basic: /, /health")
    print("- Predictions: /api/v1/predictions/*")
    print("- Analytics: /api/v1/analytics/*")
    print("- Docs: http://localhost:8000/docs")
    
    print(f"{'='*60}")

if __name__ == "__main__":
    test_week2_features()
