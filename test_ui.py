#!/usr/bin/env python3
"""
Quick test to verify the plants UI loads properly
"""

import subprocess
import time
import requests
import signal
import sys
import os

def test_plants_ui():
    """Test that the plants page loads and API works"""
    
    print("🧪 Testing Plants UI...\n")
    
    # Start server
    print("Starting Flask server...")
    process = subprocess.Popen(
        ['python', 'app.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for server to start
    server_started = False
    for i in range(15):
        try:
            response = requests.get('http://127.0.0.1:5000/', timeout=2)
            if response.status_code == 200:
                print("✅ Server started successfully")
                server_started = True
                break
        except:
            time.sleep(0.5)
    
    if not server_started:
        print("❌ Server failed to start")
        process.kill()
        return False
    
    try:
        # Test plants page loads
        print("\n1. Testing plants page loads:")
        response = requests.get('http://127.0.0.1:5000/plants', timeout=5)
        if response.status_code == 200:
            print("✅ Plants page loads successfully")
            if 'plants-grid' in response.text and 'searchInput' in response.text:
                print("✅ Search and grid elements found in HTML")
            else:
                print("⚠️  Search or grid elements missing")
        else:
            print(f"❌ Plants page failed: {response.status_code}")
        
        # Test API endpoint
        print("\n2. Testing plants API:")
        response = requests.get('http://127.0.0.1:5000/api/plants', timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✅ API returns {data['count']} plants")
                if data['plants']:
                    plant = data['plants'][0]
                    required_fields = ['id', 'name', 'slug', 'light', 'water', 'turtle_interaction']
                    missing_fields = [f for f in required_fields if f not in plant]
                    if missing_fields:
                        print(f"⚠️  Missing fields in plant data: {missing_fields}")
                    else:
                        print("✅ Plant data has all required fields")
            else:
                print(f"❌ API error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ API failed: {response.status_code}")
        
        # Test search API
        print("\n3. Testing search functionality:")
        response = requests.get('http://127.0.0.1:5000/api/plants?search=thyme', timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✅ Search returns {data['count']} results for 'thyme'")
            else:
                print(f"❌ Search error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ Search failed: {response.status_code}")
        
        print("\n✅ Plants UI testing completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False
    
    finally:
        # Clean shutdown
        print("\n🛑 Stopping server...")
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        print("✅ Server stopped")

if __name__ == '__main__':
    # Ensure we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ app.py not found. Run this from the floradex directory.")
        sys.exit(1)
    
    success = test_plants_ui()
    sys.exit(0 if success else 1)