#!/usr/bin/env python3
"""
Test API endpoints to verify all CRUD operations work
"""

import requests
import json
import os
import tempfile
from PIL import Image

BASE_URL = 'http://127.0.0.1:5001'

def test_api_endpoints():
    """Test all API endpoints"""
    
    print("🧪 Testing API endpoints...\n")
    
    # Test: GET /api/plants
    print("1. Testing GET /api/plants:")
    try:
        response = requests.get(f'{BASE_URL}/api/plants')
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Found {data['count']} plants")
            if data['plants']:
                print(f"   First plant: {data['plants'][0]['name']}")
        else:
            print(f"   ❌ Error {response.status_code}: {response.text}")
    except requests.exceptions.ConnectionError:
        print("   ❌ Could not connect to server. Make sure it's running.")
        return
    print()
    
    # Test: GET /api/plants with search
    print("2. Testing GET /api/plants?search=thyme:")
    try:
        response = requests.get(f'{BASE_URL}/api/plants?search=thyme')
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Search found {data['count']} plants")
            for plant in data['plants']:
                print(f"   - {plant['name']}")
        else:
            print(f"   ❌ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    print()
    
    # Test: GET /api/plants/1
    print("3. Testing GET /api/plants/1:")
    try:
        response = requests.get(f'{BASE_URL}/api/plants/1')
        if response.status_code == 200:
            data = response.json()
            plant = data['plant']
            print(f"   ✅ Plant: {plant['name']} ({plant['latin']})")
            print(f"   Light: {plant['light']}, Water: {plant['water']}")
            print(f"   Events: {len(plant.get('events', []))}")
        else:
            print(f"   ❌ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    print()
    
    # Test: POST /api/plants (create new plant)
    print("4. Testing POST /api/plants (create):")
    new_plant = {
        'name': 'Test Fern',
        'latin': 'Testicus fernicus',
        'categories': ['houseplant', 'fern'],
        'light': 'partial-shade',
        'water': 'high',
        'turtle_interaction': 'safe',
        'pot_size_gal': 2,
        'notes': 'Test plant for API testing'
    }
    try:
        response = requests.post(
            f'{BASE_URL}/api/plants',
            json=new_plant,
            headers={'Content-Type': 'application/json'}
        )
        if response.status_code == 201:
            data = response.json()
            created_plant = data['plant']
            print(f"   ✅ Created plant: {created_plant['name']} (ID: {created_plant['id']})")
            test_plant_id = created_plant['id']
        else:
            print(f"   ❌ Error {response.status_code}: {response.text}")
            test_plant_id = None
    except Exception as e:
        print(f"   ❌ Error: {e}")
        test_plant_id = None
    print()
    
    # Test: PUT /api/plants/:id (update)
    if test_plant_id:
        print(f"5. Testing PUT /api/plants/{test_plant_id} (update):")
        update_data = {
            'notes': 'Updated test plant with new notes',
            'pot_size_gal': 3
        }
        try:
            response = requests.put(
                f'{BASE_URL}/api/plants/{test_plant_id}',
                json=update_data,
                headers={'Content-Type': 'application/json'}
            )
            if response.status_code == 200:
                data = response.json()
                updated_plant = data['plant']
                print(f"   ✅ Updated plant: {updated_plant['name']}")
                print(f"   New pot size: {updated_plant['pot_size_gal']} gal")
            else:
                print(f"   ❌ Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        print()
    
    # Test: POST /api/plants/:id/events (log event)
    if test_plant_id:
        print(f"6. Testing POST /api/plants/{test_plant_id}/events (log event):")
        event_data = {
            'event_type': 'watered',
            'description': 'Test watering via API'
        }
        try:
            response = requests.post(
                f'{BASE_URL}/api/plants/{test_plant_id}/events',
                json=event_data,
                headers={'Content-Type': 'application/json'}
            )
            if response.status_code == 201:
                data = response.json()
                print(f"   ✅ Logged event ID: {data['event_id']}")
            else:
                print(f"   ❌ Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        print()
    
    # Test: POST /api/upload (image upload)
    print("7. Testing POST /api/upload (image upload):")
    try:
        # Create a test image
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            # Create a simple test image
            img = Image.new('RGB', (100, 100), color='green')
            img.save(tmp_file.name, 'JPEG')
            
            # Upload the image
            with open(tmp_file.name, 'rb') as f:
                files = {'file': ('test_image.jpg', f, 'image/jpeg')}
                response = requests.post(f'{BASE_URL}/api/upload', files=files)
            
            # Clean up temp file
            os.unlink(tmp_file.name)
            
        if response.status_code == 201:
            data = response.json()
            print(f"   ✅ Uploaded image: {data['filename']}")
            print(f"   Web path: {data['file_path']}")
        else:
            print(f"   ❌ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    print()
    
    # Test: DELETE /api/plants/:id (delete)
    if test_plant_id:
        print(f"8. Testing DELETE /api/plants/{test_plant_id} (delete):")
        try:
            response = requests.delete(f'{BASE_URL}/api/plants/{test_plant_id}')
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ {data['message']}")
            else:
                print(f"   ❌ Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        print()
    
    print("✅ API testing completed!")

if __name__ == '__main__':
    print("Make sure the Flask server is running on http://127.0.0.1:5000")
    print("Run: source venv/bin/activate && python app.py")
    print("Then press Enter to start tests...")
    input()
    test_api_endpoints()