"""
Zone utility functions for Floradex
Provides CRUD operations for zones
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional

DATABASE_PATH = 'database/plants.db'

def get_db_connection():
    """Get database connection with row factory for dict-like access"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_zone(zone_data: Dict) -> int:
    """Create a new zone record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Generate slug from name if not provided
    if 'slug' not in zone_data:
        zone_data['slug'] = zone_data['name'].lower().replace(' ', '-').replace('_', '-')
    
    # Set timestamps
    now = datetime.now().isoformat() + 'Z'
    zone_data['created_at'] = now
    zone_data['updated_at'] = now
    
    # Convert lists to JSON strings
    if 'images' in zone_data and isinstance(zone_data['images'], list):
        zone_data['images'] = json.dumps(zone_data['images'])
    
    try:
        cursor.execute('''
            INSERT INTO zones (slug, name, description, notes, images, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            zone_data.get('slug'),
            zone_data.get('name'),
            zone_data.get('description'),
            zone_data.get('notes'),
            zone_data.get('images'),
            zone_data.get('created_at'),
            zone_data.get('updated_at')
        ))
        
        zone_id = cursor.lastrowid
        conn.commit()
        return zone_id
        
    except sqlite3.IntegrityError as e:
        raise ValueError(f"Zone with slug '{zone_data.get('slug')}' already exists") from e
    finally:
        conn.close()

def get_zone_by_id(zone_id: int) -> Optional[Dict]:
    """Get a zone by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM zones WHERE id = ?', (zone_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        zone = dict(row)
        # Parse JSON fields
        if zone['images']:
            try:
                zone['images'] = json.loads(zone['images'])
            except json.JSONDecodeError:
                zone['images'] = []
        return zone
    return None

def get_zone_by_slug(slug: str) -> Optional[Dict]:
    """Get a zone by slug"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM zones WHERE slug = ?', (slug,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        zone = dict(row)
        # Parse JSON fields
        if zone['images']:
            try:
                zone['images'] = json.loads(zone['images'])
            except json.JSONDecodeError:
                zone['images'] = []
        return zone
    return None

def get_all_zones() -> List[Dict]:
    """Get all zones with plant counts"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT z.*, COUNT(p.id) as plant_count
        FROM zones z
        LEFT JOIN plants p ON z.id = p.zone_id
        GROUP BY z.id
        ORDER BY z.name
    ''')
    rows = cursor.fetchall()
    
    zones = []
    for row in rows:
        zone = dict(row)
        # Parse JSON fields
        if zone['images']:
            try:
                zone['images'] = json.loads(zone['images'])
            except json.JSONDecodeError:
                zone['images'] = []
        
        # Get recent plant images for collage (2-3 most recent)
        cursor.execute('''
            SELECT images, updated_at 
            FROM plants 
            WHERE zone_id = ? AND images IS NOT NULL AND images != '[]'
            ORDER BY updated_at DESC
            LIMIT 3
        ''', (zone['id'],))
        
        plant_rows = cursor.fetchall()
        recent_plant_images = []
        
        for plant_row in plant_rows:
            if plant_row['images']:
                try:
                    plant_images = json.loads(plant_row['images'])
                    if plant_images and len(plant_images) > 0:
                        # Use first image from each plant
                        recent_plant_images.append(plant_images[0])
                except json.JSONDecodeError:
                    continue
        
        zone['recent_plant_images'] = recent_plant_images
        zones.append(zone)
    
    conn.close()
    return zones

def get_zone_with_plants(zone_id: int) -> Optional[Dict]:
    """Get a zone with all its plants"""
    zone = get_zone_by_id(zone_id)
    if not zone:
        return None
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM plants WHERE zone_id = ? ORDER BY name', (zone_id,))
    plant_rows = cursor.fetchall()
    conn.close()
    
    plants = []
    for row in plant_rows:
        plant = dict(row)
        # Parse JSON fields for plants
        if plant['images']:
            try:
                plant['images'] = json.loads(plant['images'])
            except json.JSONDecodeError:
                plant['images'] = []
        plants.append(plant)
    
    zone['plants'] = plants
    return zone

def update_zone(zone_id: int, zone_data: Dict) -> bool:
    """Update a zone record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Set updated timestamp
    zone_data['updated_at'] = datetime.now().isoformat() + 'Z'
    
    # Convert lists to JSON strings
    if 'images' in zone_data and isinstance(zone_data['images'], list):
        zone_data['images'] = json.dumps(zone_data['images'])
    
    # Build dynamic update query
    fields = []
    values = []
    for key, value in zone_data.items():
        if key != 'id':  # Don't update ID
            fields.append(f"{key} = ?")
            values.append(value)
    
    if not fields:
        conn.close()
        return False
    
    values.append(zone_id)
    query = f"UPDATE zones SET {', '.join(fields)} WHERE id = ?"
    
    cursor.execute(query, values)
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    
    return rows_affected > 0

def delete_zone(zone_id: int) -> bool:
    """Delete a zone record (and unassign plants)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Unassign plants from this zone
    cursor.execute('UPDATE plants SET zone_id = NULL WHERE zone_id = ?', (zone_id,))
    
    # Delete the zone
    cursor.execute('DELETE FROM zones WHERE id = ?', (zone_id,))
    rows_affected = cursor.rowcount
    
    conn.commit()
    conn.close()
    
    return rows_affected > 0

def get_plants_without_zone() -> List[Dict]:
    """Get all plants that are not assigned to any zone"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM plants WHERE zone_id IS NULL ORDER BY name')
    rows = cursor.fetchall()
    conn.close()
    
    plants = []
    for row in rows:
        plant = dict(row)
        # Parse JSON fields
        if plant['images']:
            try:
                plant['images'] = json.loads(plant['images'])
            except json.JSONDecodeError:
                plant['images'] = []
        plants.append(plant)
    
    return plants