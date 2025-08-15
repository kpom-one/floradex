#!/usr/bin/env python3
"""
Simple API test without requiring a running server
"""

import subprocess
import time
import requests
import json
import sys
import signal

def start_server():
    """Start Flask server"""
    cmd = ['python', 'app.py']
    env = {}
    env['FLASK_ENV'] = 'testing'
    
    # Start server process
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        preexec_fn=None
    )
    
    # Wait for server to start
    for i in range(10):
        try:
            response = requests.get('http://127.0.0.1:5000/api/plants', timeout=1)
            print("✅ Server started successfully")
            return process
        except:
            time.sleep(0.5)
    
    print("❌ Server failed to start")
    process.kill()
    return None

def test_basic_endpoints():
    """Test basic API functionality"""
    
    print("🧪 Testing basic API endpoints...\n")
    
    # Test GET /api/plants
    try:
        response = requests.get('http://127.0.0.1:5000/api/plants')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET /api/plants: Found {data['count']} plants")
        else:
            print(f"❌ GET /api/plants failed: {response.status_code}")
    except Exception as e:
        print(f"❌ GET /api/plants error: {e}")
    
    # Test GET specific plant
    try:
        response = requests.get('http://127.0.0.1:5000/api/plants/1')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ GET /api/plants/1: {data['plant']['name']}")
        else:
            print(f"❌ GET /api/plants/1 failed: {response.status_code}")
    except Exception as e:
        print(f"❌ GET /api/plants/1 error: {e}")
    
    # Test POST create plant
    new_plant = {
        'name': 'API Test Plant',
        'latin': 'Testicus apiensis',
        'light': 'full-sun',
        'water': 'moderate',
        'turtle_interaction': 'safe'
    }
    try:
        response = requests.post(
            'http://127.0.0.1:5000/api/plants',
            json=new_plant,
            headers={'Content-Type': 'application/json'}
        )
        if response.status_code == 201:
            data = response.json()
            plant_id = data['plant']['id']
            print(f"✅ POST /api/plants: Created plant ID {plant_id}")
            
            # Test DELETE
            delete_response = requests.delete(f'http://127.0.0.1:5000/api/plants/{plant_id}')
            if delete_response.status_code == 200:
                print(f"✅ DELETE /api/plants/{plant_id}: Plant deleted")
            else:
                print(f"❌ DELETE failed: {delete_response.status_code}")
        else:
            print(f"❌ POST /api/plants failed: {response.status_code}")
    except Exception as e:
        print(f"❌ POST /api/plants error: {e}")

if __name__ == '__main__':
    print("Starting Flask server for API testing...")
    
    # Activate virtual environment and start server
    process = start_server()
    
    if process:
        try:
            test_basic_endpoints()
        finally:
            print("\n🛑 Stopping server...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
            print("✅ Server stopped")
    else:
        print("❌ Could not start server for testing")
        sys.exit(1)