#!/usr/bin/env python3
"""
Test form functionality and detail page display
"""

import subprocess
import time
import requests
import tempfile
import os
from PIL import Image

def test_forms_and_detail():
    """Test plant forms and detail page"""
    
    print("🧪 Testing Plant Forms & Detail Pages...\n")
    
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
        # Test add plant form loads
        print("\n1. Testing add plant form:")
        response = requests.get('http://127.0.0.1:5000/add_plant', timeout=5)
        if response.status_code == 200:
            print("✅ Add plant form loads successfully")
            if 'plantForm' in response.text and 'image-upload-area' in response.text:
                print("✅ Form elements and upload area found")
            else:
                print("⚠️  Form or upload elements missing")
        else:
            print(f"❌ Add plant form failed: {response.status_code}")
        
        # Test plant detail page
        print("\n2. Testing plant detail page:")
        response = requests.get('http://127.0.0.1:5000/plant/1', timeout=5)
        if response.status_code == 200:
            print("✅ Plant detail page loads successfully")
            if 'plant-detail' in response.text and 'care-requirements' in response.text:
                print("✅ Detail page structure found")
            else:
                print("⚠️  Detail page structure missing")
        else:
            print(f"❌ Plant detail page failed: {response.status_code}")
        
        # Test edit plant form
        print("\n3. Testing edit plant form:")
        response = requests.get('http://127.0.0.1:5000/edit_plant/1', timeout=5)
        if response.status_code == 200:
            print("✅ Edit plant form loads successfully")
            if 'plantForm' in response.text and 'Update Plant' in response.text:
                print("✅ Edit form elements found")
            else:
                print("⚠️  Edit form elements missing")
        else:
            print(f"❌ Edit plant form failed: {response.status_code}")
        
        # Test API create plant
        print("\n4. Testing plant creation via API:")
        test_plant = {
            'name': 'Test Form Plant',
            'latin': 'Testicus formicus',
            'categories': ['test', 'form'],
            'light': 'partial-sun',
            'water': 'moderate',
            'turtle_interaction': 'safe',
            'pot_size_gal': 2,
            'notes': 'Created via form test'
        }
        
        response = requests.post(
            'http://127.0.0.1:5000/api/plants',
            json=test_plant,
            headers={'Content-Type': 'application/json'},
            timeout=5
        )
        
        if response.status_code == 201:
            data = response.json()
            created_plant_id = data['plant']['id']
            print(f"✅ Plant created successfully (ID: {created_plant_id})")
            
            # Test the detail page for new plant
            detail_response = requests.get(f'http://127.0.0.1:5000/plant/{created_plant_id}', timeout=5)
            if detail_response.status_code == 200:
                print("✅ New plant detail page loads")
            else:
                print("❌ New plant detail page failed")
            
            # Test update
            update_data = {'notes': 'Updated via form test'}
            update_response = requests.put(
                f'http://127.0.0.1:5000/api/plants/{created_plant_id}',
                json=update_data,
                headers={'Content-Type': 'application/json'},
                timeout=5
            )
            
            if update_response.status_code == 200:
                print("✅ Plant update successful")
            else:
                print("❌ Plant update failed")
            
            # Clean up - delete test plant
            delete_response = requests.delete(f'http://127.0.0.1:5000/api/plants/{created_plant_id}', timeout=5)
            if delete_response.status_code == 200:
                print("✅ Test plant cleaned up")
            
        else:
            print(f"❌ Plant creation failed: {response.status_code}")
        
        # Test image upload
        print("\n5. Testing image upload:")
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            # Create test image
            img = Image.new('RGB', (200, 200), color='green')
            img.save(tmp_file.name, 'JPEG')
            
            with open(tmp_file.name, 'rb') as f:
                files = {'file': ('test_form.jpg', f, 'image/jpeg')}
                response = requests.post('http://127.0.0.1:5000/api/upload', files=files, timeout=10)
            
            os.unlink(tmp_file.name)
            
        if response.status_code == 201:
            data = response.json()
            print(f"✅ Image upload successful: {data['filename']}")
        else:
            print(f"❌ Image upload failed: {response.status_code}")
        
        print("\n✅ Form and detail page testing completed!")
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
        exit(1)
    
    success = test_forms_and_detail()
    exit(0 if success else 1)