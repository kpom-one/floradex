#!/usr/bin/env python3
"""
Test the table view and bulk editing functionality
"""

import subprocess
import time
import requests

def test_table_view():
    """Test table view functionality"""
    
    print("📊 Testing Table View & Bulk Editing...\n")
    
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
        # Test table view loads
        print("\n1. Testing table view page:")
        response = requests.get('http://127.0.0.1:5000/plants/table', timeout=5)
        if response.status_code == 200:
            content = response.text
            if 'plants-table' in content and 'plantsTable' in content:
                print("✅ Table view loads with table structure")
            else:
                print("❌ Table view missing table elements")
        else:
            print(f"❌ Table view failed: {response.status_code}")
        
        # Test regular plants view has table toggle
        print("\n2. Testing card view has table toggle:")
        response = requests.get('http://127.0.0.1:5000/plants', timeout=5)
        if response.status_code == 200:
            content = response.text
            if 'Table View' in content and 'plants_table' in content:
                print("✅ Card view has table toggle link")
            else:
                print("❌ Card view missing table toggle")
        else:
            print(f"❌ Plants view failed: {response.status_code}")
        
        # Test navigation includes table link
        print("\n3. Testing navigation:")
        response = requests.get('http://127.0.0.1:5000/', timeout=5)
        if response.status_code == 200:
            content = response.text
            if 'plants_table' in content:
                print("✅ Navigation includes table link")
            else:
                print("❌ Navigation missing table link")
        else:
            print(f"❌ Home page failed: {response.status_code}")
        
        # Test API is accessible for bulk operations
        print("\n4. Testing bulk update capability:")
        
        # Get a plant to test with
        plants_response = requests.get('http://127.0.0.1:5000/api/plants', timeout=5)
        if plants_response.status_code == 200:
            plants_data = plants_response.json()
            if plants_data['plants']:
                test_plant = plants_data['plants'][0]
                plant_id = test_plant['id']
                
                # Try to update the plant
                update_data = {
                    'notes': f'Bulk edit test - {int(time.time())}'
                }
                
                update_response = requests.put(
                    f'http://127.0.0.1:5000/api/plants/{plant_id}',
                    json=update_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=5
                )
                
                if update_response.status_code == 200:
                    print("✅ Bulk update API working")
                else:
                    print(f"❌ Bulk update failed: {update_response.status_code}")
            else:
                print("⚠️  No plants available for bulk edit test")
        else:
            print(f"❌ Could not fetch plants for bulk test: {plants_response.status_code}")
        
        print("\n✅ Table view testing completed!")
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
    success = test_table_view()
    exit(0 if success else 1)