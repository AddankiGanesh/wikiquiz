"""Quick test script to verify the API is working"""
import requests
import json

BASE_URL = "http://127.0.0.1:8080"

print("Testing Wiki Quiz Generator API...")
print("=" * 50)

# Test 1: Root endpoint
print("\n1. Testing root endpoint (GET /)...")
try:
    resp = requests.get(f"{BASE_URL}/")
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        print(f"   Response: {json.dumps(resp.json(), indent=2)}")
    else:
        print(f"   Error: {resp.text}")
except Exception as e:
    print(f"   Error: {e}")

# Test 2: History endpoint
print("\n2. Testing history endpoint (GET /api/history)...")
try:
    resp = requests.get(f"{BASE_URL}/api/history")
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Found {len(data)} articles in history")
        if data:
            print(f"   First article: {data[0].get('title', 'N/A')}")
    else:
        print(f"   Error: {resp.text}")
except Exception as e:
    print(f"   Error: {e}")

#
# Test 3: Generate quiz
print("\n3. Testing generate endpoint (POST /api/generate)...")
try:
    payload = {"url": "https://en.wikipedia.org/wiki/Alan_Turing"}
    resp = requests.post(f"{BASE_URL}/api/generate", json=payload)
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print("   Keys:", list(data.keys()))
        print("   Title:", data.get("title"))
        print("   Quiz length:", len(data.get("quiz", [])))
    else:
        print(f"   Error body: {resp.text[:400]}")
except Exception as e:
    print(f"   Error: {e}")

# Test 4: API docs
print("\n4. Testing API docs (GET /docs)...")
try:
    resp = requests.get(f"{BASE_URL}/docs")
    print(f"   Status: {resp.status_code}")
    if resp.status_code == 200:
        print("   API documentation is accessible")
except Exception as e:
    print(f"   Error: {e}")

print("\n" + "=" * 50)
print("Test complete!")
print("\nTo test quiz generation, use the frontend or:")
print(f'  curl -X POST "{BASE_URL}/api/generate" \\')
print('    -H "Content-Type: application/json" \\')
print('    -d \'{\"url\": \"https://en.wikipedia.org/wiki/Alan_Turing\"}\'')

