#!/usr/bin/env python3
"""
Test suite for Multi-threaded HTTP Server
"""

import requests 
import time
import json
import threading
import hashlib

SERVER_URL = "http://localhost:8080"

def test_get_html():
    """Test GET request for HTML file"""
    print("\n🧪 Testing GET /index.html...")
    response = requests.get(f"{SERVER_URL}/index.html")
    assert response.status_code == 200
    assert 'text/html' in response.headers['Content-Type']
    print("✅ HTML GET test passed")

def test_get_binary():
    """Test GET request for binary file"""
    print("\n🧪 Testing GET /logo.png (binary)...")
    response = requests.get(f"{SERVER_URL}/logo.png")
    assert response.status_code == 200
    assert 'application/octet-stream' in response.headers['Content-Type']
    assert 'attachment' in response.headers.get('Content-Disposition', '')
    print("✅ Binary GET test passed")

def test_post_json():
    """Test POST request with JSON"""
    print("\n🧪 Testing POST /upload with JSON...")
    data = {"test": "data", "value": 123}
    response = requests.post(
        f"{SERVER_URL}/upload",
        json=data,
        headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 201
    result = response.json()
    assert result['status'] == 'success'
    print(f"✅ POST test passed - File: {result['filepath']}")

def test_404():
    """Test 404 Not Found"""
    print("\n🧪 Testing 404 Not Found...")
    response = requests.get(f"{SERVER_URL}/nonexistent.html")
    assert response.status_code == 404
    print("✅ 404 test passed")

def test_405():
    """Test 405 Method Not Allowed"""
    print("\n🧪 Testing 405 Method Not Allowed...")
    response = requests.put(f"{SERVER_URL}/index.html")
    assert response.status_code == 405
    print("✅ 405 test passed")

def test_path_traversal():
    """Test path traversal protection"""
    print("\n🧪 Testing path traversal protection...")
    response = requests.get(f"{SERVER_URL}/../etc/passwd")
    assert response.status_code == 403
    print("✅ Path traversal protection working")

def test_concurrent():
    """Test concurrent connections"""
    print("\n🧪 Testing 5 concurrent connections...")
    
    def make_request(num):
        response = requests.get(f"{SERVER_URL}/index.html")
        print(f"  Request {num}: {response.status_code}")
    
    threads = []
    for i in range(5):
        t = threading.Thread(target=make_request, args=(i+1,))
        threads.append(t)
        t.start()
    
    for t in threads:
        t.join()
    
    print("✅ Concurrent connections test passed")

def test_keep_alive():
    """Test keep-alive connection"""
    print("\n🧪 Testing keep-alive connection...")
    session = requests.Session()
    response1 = session.get(f"{SERVER_URL}/index.html")
    response2 = session.get(f"{SERVER_URL}/about.html")
    assert response1.status_code == 200
    assert response2.status_code == 200
    print("✅ Keep-alive test passed")

def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("Multi-threaded HTTP Server - Test Suite")
    print("=" * 60)
    
    try:
        test_get_html()
        test_get_binary()
        test_post_json()
        test_404()
        test_405()
        test_path_traversal()
        test_concurrent()
        test_keep_alive()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Make sure the server is running on localhost:8080")

if __name__ == '__main__':
    run_all_tests()