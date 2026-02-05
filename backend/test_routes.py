"""
Test script for Water Usage Prediction API
"""

import requests
import json
import time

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
        
        print(f"\n{'='*50}")
        print(f"Testing: {method} {endpoint}")
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        print(f"{'='*50}")
        
        return response.status_code == 200
        
    except requests.exceptions.ConnectionError:
        print(f"\n❌ ERROR: Could not connect to {url}")
        print("Make sure the server is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Testing Water Usage Prediction API")
    print("Make sure the server is running on http://localhost:8000")
    
    # Test 1: Root endpoint
    print("\n📍 Test 1: Root Endpoint")
    test_route("/")
    
    # Test 2: Health endpoint
    print("\n📍 Test 2: Health Check")
    test_route("/health")
    
    # Test 3: Try to test prediction endpoint (may not work in basic mode)
    print("\n📍 Test 3: Sample Features Endpoint")
    test_route("/api/v1/predictions/sample-features")
    
    # Test 4: Try models list (may not work in basic mode)
    print("\n📍 Test 4: Models List")
    test_route("/api/v1/models")
    
    print("\n✅ API Testing Complete!")
    print("\n💡 Tips:")
    print("- Open http://localhost:8000 in your browser for the API docs")
    print("- Open http://localhost:8000/docs for interactive API documentation")
    print("- The server should show 'mode: basic' if running in fallback mode")

if __name__ == "__main__":
    main()
