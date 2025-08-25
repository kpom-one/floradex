#!/usr/bin/env python3
"""
Floradex - A simple plant database application
Local tool for managing plant information with images
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_from_directory, Response
import sqlite3
import os
import uuid
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from PIL import Image
from functools import wraps
from db_utils import (
    get_all_plants, get_plant_by_id, get_plant_by_slug,
    create_plant, update_plant, delete_plant,
    log_event, get_plant_events
)
from zone_utils import (
    get_all_zones, get_zone_by_id, get_zone_with_plants,
    create_zone, update_zone, delete_zone
)
from database import init_database

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'floradex-development-key-change-in-production')

# Authentication setup
def check_auth(username, password):
    """Check if username/password combination is valid"""
    admin_user = os.environ.get('FLORADEX_ADMIN_USER', 'admin')
    admin_pass = os.environ.get('FLORADEX_ADMIN_PASSWORD', 'floradex123')
    return username == admin_user and password == admin_pass

def authenticate():
    """Send 401 response with authentication challenge"""
    return Response('Login Required', 401, {'WWW-Authenticate': 'Basic realm="Floradex Admin"'})

def requires_auth(f):
    """Decorator to require authentication for routes"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated

def is_authenticated():
    """Check if current request is authenticated"""
    auth = request.authorization
    return auth and check_auth(auth.username, auth.password)

# Add custom filter for line breaks
@app.template_filter('nl2br')
def nl2br_filter(text):
    """Convert newlines to HTML line breaks"""
    if not text:
        return text
    return text.replace('\n', '<br>\n')

UPLOAD_FOLDER = 'data/images'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def process_image(image_path, max_size=(1200, 1200)):
    """Resize image to reasonable size while maintaining aspect ratio"""
    try:
        with Image.open(image_path) as img:
            # Convert RGBA to RGB if necessary
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            # Resize if larger than max_size
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save with optimization
            img.save(image_path, 'JPEG', optimize=True, quality=85)
    except Exception as e:
        print(f"Error processing image {image_path}: {e}")
        # If processing fails, leave original file

def calculate_days_since_watering(last_watering_event):
    """Calculate days since last watering"""
    if not last_watering_event:
        return None  # Never watered
    
    try:
        # Parse the event date
        event_date = datetime.fromisoformat(last_watering_event['event_date'].replace('Z', '+00:00'))
        now = datetime.now(event_date.tzinfo)
        delta = now - event_date
        return delta.days
    except:
        return None

def calculate_water_status(plant, last_watering_event):
    """Calculate watering status based on plant water needs and last watering"""
    water_need = plant.get('water', 'moderate')
    days_since = calculate_days_since_watering(last_watering_event)
    
    # Define watering frequency thresholds
    thresholds = {
        'low': {'good': 7, 'due': 14, 'overdue': 21},      # Weekly to bi-weekly
        'moderate': {'good': 3, 'due': 7, 'overdue': 10},  # 2-3 times per week  
        'high': {'good': 1, 'due': 3, 'overdue': 5}        # Daily to every few days
    }
    
    if days_since is None:
        return 'never_watered'
    
    threshold = thresholds.get(water_need, thresholds['moderate'])
    
    if days_since <= threshold['good']:
        return 'good'           # Recently watered
    elif days_since <= threshold['due']:
        return 'due'            # Due for watering
    elif days_since <= threshold['overdue']:
        return 'overdue'        # Overdue for watering
    else:
        return 'critical'       # Critically overdue


@app.route('/')
def index():
    """Main page - zones landing"""
    return render_template('zones.html', is_authenticated=is_authenticated())

@app.route('/plants')
def plants():
    """Plant list page"""
    return render_template('plants.html', is_authenticated=is_authenticated())

@app.route('/plants/table')
def plants_table():
    """Plant table view for bulk editing"""
    return render_template('plants_table.html', is_authenticated=is_authenticated())

@app.route('/plant/<int:plant_id>')
def plant_detail(plant_id):
    """Individual plant detail page"""
    plant = get_plant_by_id(plant_id)
    
    if not plant:
        flash('Plant not found')
        return redirect(url_for('plants'))
    
    # Get plant events
    events = get_plant_events(plant_id)
    plant['events'] = events
    
    return render_template('plant_detail.html', plant=plant, is_authenticated=is_authenticated())

@app.route('/add_plant', methods=['GET', 'POST'])
@requires_auth
def add_plant():
    """Add new plant form and handler"""
    return render_template('add_plant.html', is_authenticated=is_authenticated())

@app.route('/edit_plant/<int:plant_id>', methods=['GET'])
@requires_auth
def edit_plant(plant_id):
    """Edit plant form"""
    plant = get_plant_by_id(plant_id)
    
    if not plant:
        flash('Plant not found')
        return redirect(url_for('plants'))
    
    return render_template('edit_plant.html', plant=plant, is_authenticated=is_authenticated())

# API Routes
@app.route('/api/plants', methods=['GET'])
def api_get_plants():
    """Get all plants with optional search"""
    try:
        search = request.args.get('search', '').strip()
        plants = get_all_plants()
        
        # Simple search filter
        if search:
            search_lower = search.lower()
            plants = [p for p in plants if 
                     search_lower in p['name'].lower() or 
                     (p['latin'] and search_lower in p['latin'].lower()) or
                     (p['notes'] and search_lower in p['notes'].lower())]
        
        return jsonify({
            'success': True,
            'plants': plants,
            'count': len(plants)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants/<int:plant_id>', methods=['GET'])
def api_get_plant(plant_id):
    """Get single plant by ID"""
    try:
        plant = get_plant_by_id(plant_id)
        if not plant:
            return jsonify({'success': False, 'error': 'Plant not found'}), 404
        
        # Get plant events
        events = get_plant_events(plant_id)
        plant['events'] = events
        
        return jsonify({
            'success': True,
            'plant': plant
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants', methods=['POST'])
@requires_auth
def api_create_plant():
    """Create a new plant"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        if not data.get('name'):
            return jsonify({'success': False, 'error': 'Plant name is required'}), 400
        
        plant_id = create_plant(data)
        plant = get_plant_by_id(plant_id)
        
        return jsonify({
            'success': True,
            'plant': plant,
            'message': 'Plant created successfully'
        }), 201
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants/<int:plant_id>', methods=['PUT'])
@requires_auth
def api_update_plant(plant_id):
    """Update a plant"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Check if plant exists
        existing_plant = get_plant_by_id(plant_id)
        if not existing_plant:
            return jsonify({'success': False, 'error': 'Plant not found'}), 404
        
        success = update_plant(plant_id, data)
        if not success:
            return jsonify({'success': False, 'error': 'Update failed'}), 500
        
        updated_plant = get_plant_by_id(plant_id)
        return jsonify({
            'success': True,
            'plant': updated_plant,
            'message': 'Plant updated successfully'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants/<int:plant_id>', methods=['DELETE'])
@requires_auth
def api_delete_plant(plant_id):
    """Delete a plant"""
    try:
        # Check if plant exists
        existing_plant = get_plant_by_id(plant_id)
        if not existing_plant:
            return jsonify({'success': False, 'error': 'Plant not found'}), 404
        
        success = delete_plant(plant_id)
        if not success:
            return jsonify({'success': False, 'error': 'Delete failed'}), 500
        
        return jsonify({
            'success': True,
            'message': f'Plant "{existing_plant["name"]}" deleted successfully'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants/<int:plant_id>/events', methods=['POST'])
def api_log_event(plant_id):
    """Log an event for a plant"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        if not data.get('event_type'):
            return jsonify({'success': False, 'error': 'Event type is required'}), 400
        
        # Check if plant exists
        plant = get_plant_by_id(plant_id)
        if not plant:
            return jsonify({'success': False, 'error': 'Plant not found'}), 404
        
        event_id = log_event(
            plant_id,
            data['event_type'],
            data.get('description'),
            data.get('event_date')
        )
        
        return jsonify({
            'success': True,
            'event_id': event_id,
            'message': 'Event logged successfully'
        }), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/upload', methods=['POST'])
@requires_auth
def api_upload_image():
    """Handle image upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False, 
                'error': f'File type not allowed. Use: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Create upload directory if it doesn't exist
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Generate unique filename
        file_ext = file.filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        # Save file
        file.save(file_path)
        
        # Process/resize image
        process_image(file_path)
        
        # Return web-accessible path
        web_path = f"/images/{unique_filename}"
        
        return jsonify({
            'success': True,
            'file_path': web_path,
            'filename': unique_filename,
            'message': 'Image uploaded successfully'
        }), 201
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Zone Routes
@app.route('/zone/<int:zone_id>')
def zone_detail(zone_id):
    """Zone detail page"""
    zone = get_zone_with_plants(zone_id)
    
    if not zone:
        flash('Zone not found')
        return redirect(url_for('index'))
    
    return render_template('zone_detail.html', zone=zone, is_authenticated=is_authenticated())

@app.route('/add_zone', methods=['GET', 'POST'])
@requires_auth
def add_zone():
    """Add new zone form and handler"""
    return render_template('add_zone.html', is_authenticated=is_authenticated())

@app.route('/zone/<int:zone_id>/edit', methods=['GET'])
@requires_auth
def edit_zone(zone_id):
    """Edit zone form"""
    zone = get_zone_by_id(zone_id)
    
    if not zone:
        flash('Zone not found')
        return redirect(url_for('index'))
    
    return render_template('edit_zone.html', zone=zone, is_authenticated=is_authenticated())

@app.route('/zone/<int:zone_id>/watering', methods=['GET'])
def zone_watering(zone_id):
    """Zone watering checklist view"""
    zone = get_zone_by_id(zone_id)
    
    if not zone:
        flash('Zone not found')
        return redirect(url_for('index'))
    
    return render_template('zone_watering.html', zone=zone, is_authenticated=is_authenticated())

@app.route('/zone/<int:zone_id>/associate', methods=['GET'])
@requires_auth
def associate_plant(zone_id):
    """Associate plant to zone page"""
    zone = get_zone_by_id(zone_id)
    
    if not zone:
        flash('Zone not found')
        return redirect(url_for('index'))
    
    return render_template('associate_plant.html', zone=zone, is_authenticated=is_authenticated())

# Zones API Routes
@app.route('/api/zones', methods=['GET'])
def api_get_zones():
    """Get all zones with plant counts"""
    try:
        zones = get_all_zones()
        return jsonify({
            'success': True,
            'zones': zones,
            'count': len(zones)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/zones/<int:zone_id>', methods=['GET'])
def api_get_zone(zone_id):
    """Get single zone by ID with plants"""
    try:
        zone = get_zone_with_plants(zone_id)
        if not zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        return jsonify({
            'success': True,
            'zone': zone
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/zones', methods=['POST'])
@requires_auth
def api_create_zone():
    """Create a new zone"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        if not data.get('name'):
            return jsonify({'success': False, 'error': 'Zone name is required'}), 400
        
        zone_id = create_zone(data)
        zone = get_zone_by_id(zone_id)
        
        return jsonify({
            'success': True,
            'zone': zone,
            'message': 'Zone created successfully'
        }), 201
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/zones/<int:zone_id>', methods=['PUT'])
@requires_auth
def api_update_zone(zone_id):
    """Update a zone"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        # Check if zone exists
        existing_zone = get_zone_by_id(zone_id)
        if not existing_zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        success = update_zone(zone_id, data)
        if not success:
            return jsonify({'success': False, 'error': 'Update failed'}), 500
        
        updated_zone = get_zone_by_id(zone_id)
        return jsonify({
            'success': True,
            'zone': updated_zone,
            'message': 'Zone updated successfully'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/zones/<int:zone_id>', methods=['DELETE'])
@requires_auth
def api_delete_zone(zone_id):
    """Delete a zone"""
    try:
        # Check if zone exists
        existing_zone = get_zone_by_id(zone_id)
        if not existing_zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        success = delete_zone(zone_id)
        if not success:
            return jsonify({'success': False, 'error': 'Delete failed'}), 500
        
        return jsonify({
            'success': True,
            'message': f'Zone "{existing_zone["name"]}" deleted successfully'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants/<int:plant_id>/associate-zone', methods=['POST'])
@requires_auth
def api_associate_plant_zone(plant_id):
    """Associate a plant with a zone"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': 'No data provided'}), 400
        
        zone_id = data.get('zone_id')
        if not zone_id:
            return jsonify({'success': False, 'error': 'Zone ID is required'}), 400
        
        # Check if plant exists
        plant = get_plant_by_id(plant_id)
        if not plant:
            return jsonify({'success': False, 'error': 'Plant not found'}), 404
        
        # Check if zone exists
        zone = get_zone_by_id(zone_id)
        if not zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        # Update plant's zone
        success = update_plant(plant_id, {'zone_id': zone_id})
        if not success:
            return jsonify({'success': False, 'error': 'Failed to associate plant with zone'}), 500
        
        return jsonify({
            'success': True,
            'message': f'Plant "{plant["name"]}" associated with zone "{zone["name"]}"'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/zone/<int:zone_id>/watering-status', methods=['GET'])
def api_zone_watering_status(zone_id):
    """Get watering status for all plants in a zone"""
    try:
        zone = get_zone_by_id(zone_id)
        if not zone:
            return jsonify({'success': False, 'error': 'Zone not found'}), 404
        
        zone_with_plants = get_zone_with_plants(zone_id)
        plants = zone_with_plants.get('plants', [])
        
        # Calculate watering status for each plant
        watering_data = []
        for plant in plants:
            # Get last watering event
            events = get_plant_events(plant['id'])
            last_watering = None
            
            for event in events:
                if event['event_type'] == 'watered':
                    last_watering = event
                    break
            
            watering_data.append({
                'plant': plant,
                'last_watering': last_watering,
                'days_since_water': calculate_days_since_watering(last_watering),
                'water_status': calculate_water_status(plant, last_watering)
            })
        
        return jsonify({
            'success': True,
            'zone': zone,
            'watering_data': watering_data
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants/<int:plant_id>/water', methods=['POST'])
@requires_auth
def api_water_plant(plant_id):
    """Log that a plant was watered"""
    try:
        data = request.get_json() or {}
        
        # Check if plant exists
        plant = get_plant_by_id(plant_id)
        if not plant:
            return jsonify({'success': False, 'error': 'Plant not found'}), 404
        
        # Log watering event
        event_id = log_event(
            plant_id,
            'watered',
            data.get('description', 'Plant watered'),
            data.get('event_date')
        )
        
        return jsonify({
            'success': True,
            'event_id': event_id,
            'message': f'Logged watering for {plant["name"]}'
        }), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/plants/<int:plant_id>/skip-water', methods=['POST'])
@requires_auth
def api_skip_water_plant(plant_id):
    """Log that watering was skipped for a plant"""
    try:
        data = request.get_json() or {}
        
        # Check if plant exists
        plant = get_plant_by_id(plant_id)
        if not plant:
            return jsonify({'success': False, 'error': 'Plant not found'}), 404
        
        # Log skip event
        event_id = log_event(
            plant_id,
            'watering_skipped',
            data.get('description', 'Watering skipped intentionally'),
            data.get('event_date')
        )
        
        return jsonify({
            'success': True,
            'event_id': event_id,
            'message': f'Logged watering skip for {plant["name"]}'
        }), 201
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/images/<filename>')
def serve_plant_image(filename):
    """Serve plant images"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/images/plants/<filename>')
def serve_plant_image_legacy(filename):
    """Serve plant images (legacy path for backward compatibility)"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

if __name__ == '__main__':
    init_database()
    app.run(debug=True, host='0.0.0.0', port=5000)
