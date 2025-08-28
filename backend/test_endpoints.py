#!/usr/bin/env python3

import requests
import json

def test_endpoint(url, method='GET', data=None):
    try:
        if method == 'POST':
            response = requests.post(url, json=data, timeout=10)
        else:
            response = requests.get(url, timeout=10)
        
        print(f"{method} {url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            print(f"✓ Success: {response.json()}")
        else:
            print(f"❌ Error: {response.text}")
        print("-" * 50)
        
    except Exception as e:
        print(f"❌ Connection error for {url}: {e}")
        print("-" * 50)

def main():
    base_url = "http://localhost:5000"
    
    print("=== Testing Backend Endpoints ===\n")
    
    # Test analytics (GET)
    test_endpoint(f"{base_url}/analytics")
    
    # Test search endpoints (POST)
    test_endpoint(f"{base_url}/search/influencers", 'POST', {})
    test_endpoint(f"{base_url}/search/advertisers", 'POST', {})
    test_endpoint(f"{base_url}/search/keywords", 'POST', {"keywords": ["crypto", "defi"]})
    
    # Test profiles endpoint (GET)
    test_endpoint(f"{base_url}/profiles")

if __name__ == "__main__":
    main()
