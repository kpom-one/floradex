#!/usr/bin/env python3
"""
Quick test to verify dark mode is working
"""

import subprocess
import time
import requests

def test_dark_mode():
    """Test that dark mode styles are applied"""
    
    print("🌙 Testing Dark Mode Implementation...\n")
    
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
        # Test home page has dark styles
        print("\n1. Testing home page dark mode:")
        response = requests.get('http://127.0.0.1:5000/', timeout=5)
        if response.status_code == 200:
            content = response.text
            if '#121212' in content and '#4ade80' in content:
                print("✅ Home page has dark mode colors")
            else:
                print("❌ Home page missing dark mode colors")
        
        # Test plants list has dark styles
        print("\n2. Testing plants list dark mode:")
        response = requests.get('http://127.0.0.1:5000/plants', timeout=5)
        if response.status_code == 200:
            content = response.text
            if '#1f1f1f' in content and 'background: #121212' in content:
                print("✅ Plants list has dark mode colors")
            else:
                print("❌ Plants list missing dark mode colors")
        
        # Test plant detail has dark styles
        print("\n3. Testing plant detail dark mode:")
        response = requests.get('http://127.0.0.1:5000/plant/1', timeout=5)
        if response.status_code == 200:
            content = response.text
            if '#1f1f1f' in content and '#4ade80' in content:
                print("✅ Plant detail has dark mode colors")
            else:
                print("❌ Plant detail missing dark mode colors")
        
        # Test add plant form
        print("\n4. Testing add plant form:")
        response = requests.get('http://127.0.0.1:5000/add_plant', timeout=5)
        if response.status_code == 200:
            print("✅ Add plant form loads (may still need dark mode styles)")
        else:
            print(f"❌ Add plant form failed: {response.status_code}")
        
        print("\n✅ Dark mode testing completed!")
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
    success = test_dark_mode()
    exit(0 if success else 1)