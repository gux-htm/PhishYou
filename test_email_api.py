import http.client
import json

print("=" * 70)
print("TESTING EMAIL API ENDPOINTS")
print("=" * 70)
print()

try:
    # Test email status endpoint
    print("Testing: GET /api/v1/email/status")
    print("-" * 70)
    
    conn = http.client.HTTPConnection("127.0.0.1", 8000, timeout=10)
    conn.request("GET", "/api/v1/email/status")
    response = conn.getresponse()
    data = response.read().decode()
    
    print(f"Status Code: {response.status}")
    print(f"Response:")
    
    if response.status == 200:
        result = json.loads(data)
        print(json.dumps(result, indent=2))
        print()
        print("=" * 70)
        print("EMAIL SERVICE STATUS:")
        print("=" * 70)
        print(f"Enabled:       {result.get('enabled')}")
        print(f"Demo Mode:     {result.get('demo_mode')}")
        print(f"Provider:      {result.get('provider')}")
        print(f"From Email:    {result.get('from_email')}")
        print(f"SMTP Host:     {result.get('smtp_host')}")
        print(f"SMTP Port:     {result.get('smtp_port')}")
        print(f"Message:       {result.get('message')}")
        print("=" * 70)
        
        if result.get('enabled') and not result.get('demo_mode'):
            print("✅ EMAIL SYSTEM IS FULLY OPERATIONAL!")
        elif result.get('demo_mode'):
            print("⚠️  EMAIL SYSTEM IS IN DEMO MODE")
        else:
            print("❌ EMAIL SYSTEM IS NOT ENABLED")
    else:
        print(f"Error: {data}")
    
    conn.close()
    
except Exception as e:
    print(f"❌ Test failed: {e}")
    import traceback
    traceback.print_exc()

print()
