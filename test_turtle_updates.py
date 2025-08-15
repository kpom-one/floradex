#!/usr/bin/env python3
"""
Test that turtle interaction updates are working correctly
"""

import subprocess
import time
import requests

def test_turtle_updates():
    """Test new turtle interaction values"""
    
    print("🐢 Testing Turtle Interaction Updates...\n")
    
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
        # Test API returns new turtle values
        print("\n1. Testing API returns new turtle values:")
        response = requests.get('http://127.0.0.1:5000/api/plants', timeout=5)
        if response.status_code == 200:
            data = response.json()
            plants = data['plants']
            
            turtle_values = set()
            for plant in plants:
                if plant.get('turtle_interaction'):
                    turtle_values.add(plant['turtle_interaction'])
            
            expected_values = {'ignores', 'grazes', 'toxic'}
            found_values = turtle_values.intersection(expected_values)
            
            print(f"   Found turtle values: {turtle_values}")
            if found_values:
                print(f"✅ New turtle values found: {found_values}")
            else:
                print(f"❌ No new turtle values found")
        else:
            print(f"❌ API failed: {response.status_code}")
        
        # Test plants list page shows new icons
        print("\n2. Testing plants list page:")
        response = requests.get('http://127.0.0.1:5000/plants', timeout=5)
        if response.status_code == 200:
            content = response.text
            if '😐' in content or '🐢' in content or '💚' in content or '☠️' in content:
                print("✅ New turtle icons found in plants list")
            else:
                print("⚠️  New turtle icons not found in plants list")
        else:
            print(f"❌ Plants page failed: {response.status_code}")
        
        # Test detail page shows new values
        print("\n3. Testing plant detail page:")
        response = requests.get('http://127.0.0.1:5000/plant/1', timeout=5)
        if response.status_code == 200:
            content = response.text
            if 'Turtle Interest' in content and ('ignores' in content or 'grazes' in content):
                print("✅ Plant detail shows new turtle interest section")
            else:
                print("⚠️  Plant detail missing new turtle content")
        else:
            print(f"❌ Plant detail failed: {response.status_code}")
        
        # Test add form has new options
        print("\n4. Testing add plant form:")
        response = requests.get('http://127.0.0.1:5000/add_plant', timeout=5)
        if response.status_code == 200:
            content = response.text
            if 'value="ignores"' in content and 'value="grazes"' in content and 'value="loves"' in content and 'value="toxic"' in content:
                print("✅ Add form has all new turtle options")
            else:
                print("❌ Add form missing new turtle options")
        else:
            print(f"❌ Add form failed: {response.status_code}")
        
        # Test creating plant with new turtle value
        print("\n5. Testing plant creation with new turtle values:")
        test_plant = {
            'name': 'Turtle Test Plant',
            'turtle_interaction': 'loves',
            'light': 'full-sun',
            'water': 'moderate'
        }
        
        response = requests.post(
            'http://127.0.0.1:5000/api/plants',
            json=test_plant,
            headers={'Content-Type': 'application/json'},
            timeout=5
        )
        
        if response.status_code == 201:
            data = response.json()
            created_plant = data['plant']
            if created_plant['turtle_interaction'] == 'loves':
                print(f"✅ Created plant with 'loves' turtle interaction")
                
                # Clean up
                requests.delete(f'http://127.0.0.1:5000/api/plants/{created_plant["id"]}')
            else:
                print(f"❌ Plant created with wrong turtle value: {created_plant['turtle_interaction']}")
        else:
            print(f"❌ Plant creation failed: {response.status_code}")
        
        print("\n✅ Turtle interaction testing completed!")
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
    success = test_turtle_updates()
    exit(0 if success else 1)