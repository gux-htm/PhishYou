#!/usr/bin/env python
"""Quick API test script."""
import sys
import socket

def test_connection():
    """Test if server is reachable."""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex(('127.0.0.1', 8000))
        sock.close()
        
        if result == 0:
            print("✅ Port 8000 is open and accepting connections")
            return True
        else:
            print(f"❌ Cannot connect to port 8000 (error code: {result})")
            return False
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

def test_http():
    """Test HTTP request."""
    try:
        import http.client
        conn = http.client.HTTPConnection("localhost", 8000, timeout=10)
        
        # Try root first
        print("   Testing root /...")
        conn.request("GET", "/")
        response = conn.getresponse()
        data = response.read().decode()
        
        print(f"   ✅ Root Response: {response.status} {response.reason}")
        print(f"   📦 Body preview: {data[:200]}...")
        conn.close()
        
        # Try ping
        print("\n   Testing /api/v1/ping...")
        conn = http.client.HTTPConnection("localhost", 8000, timeout=10)
        conn.request("GET", "/api/v1/ping")
        response = conn.getresponse()
        data = response.read().decode()
        
        print(f"   ✅ Ping Response: {response.status} {response.reason}")
        print(f"   📦 Body: {data}")
        conn.close()
        return True
    except Exception as e:
        print(f"   ❌ HTTP request failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 Testing PhishYou API...\n")
    
    print("1️⃣  Testing socket connection...")
    if not test_connection():
        sys.exit(1)
    
    print("\n2️⃣  Testing HTTP request...")
    if not test_http():
        sys.exit(1)
    
    print("\n🎉 All tests passed!")
