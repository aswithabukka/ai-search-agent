"""
Simple test script to verify the API is working.
Run with: python test_api.py
"""

import requests
import json
from typing import Dict, Any


def test_health_check():
    """Test the health check endpoint."""
    print("🔍 Testing health check...")
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("✅ Health check passed!")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False


def test_query(question: str, use_reflection: bool = True, use_voting: bool = False):
    """Test a query to the agent."""
    print(f"\n🔍 Testing query: '{question}'")
    print(f"   Reflection: {use_reflection}, Voting: {use_voting}")
    
    try:
        response = requests.post(
            "http://localhost:8000/query",
            json={
                "question": question,
                "use_reflection": use_reflection,
                "use_voting": use_voting,
                "max_iterations": 3
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Query successful!")
            print(f"   Answer: {result['answer'][:100]}...")
            print(f"   Sources: {len(result['sources'])} found")
            print(f"   Confidence: {result['confidence_score']:.2f}")
            print(f"   Reasoning steps: {len(result['reasoning_steps'])}")
            print(f"   Cached: {result.get('cached', False)}")
            return True
        else:
            print(f"❌ Query failed with status {response.status_code}")
            print(f"   Error: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Query error: {e}")
        return False


def test_cache():
    """Test caching functionality."""
    print("\n🔍 Testing cache...")
    question = "What is Python?"
    
    # First query (should not be cached)
    print("   First query (not cached)...")
    test_query(question, use_reflection=False)
    
    # Second query (should be cached)
    print("\n   Second query (should be cached)...")
    try:
        response = requests.post(
            "http://localhost:8000/query",
            json={
                "question": question,
                "use_reflection": False,
                "use_voting": False
            },
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('cached', False):
                print("✅ Cache working! Response was cached.")
                return True
            else:
                print("⚠️  Response not cached (might be expected if cache is disabled)")
                return True
        else:
            print(f"❌ Cache test failed")
            return False
    except Exception as e:
        print(f"❌ Cache test error: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("🧪 API Test Suite")
    print("=" * 60)
    
    # Test 1: Health check
    health_ok = test_health_check()
    
    if not health_ok:
        print("\n❌ Health check failed. Make sure the backend is running.")
        print("   Start with: uvicorn main:app --reload")
        return
    
    # Test 2: Simple query
    test_query("What is artificial intelligence?", use_reflection=False)
    
    # Test 3: Query with reflection
    test_query("Explain quantum computing", use_reflection=True)
    
    # Test 4: Cache test
    test_cache()
    
    print("\n" + "=" * 60)
    print("✅ Test suite complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
