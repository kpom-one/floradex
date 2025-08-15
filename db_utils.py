"""
Database utility functions for Floradex plant database
Provides CRUD operations for plants and events
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple

DATABASE_PATH = 'database/plants.db'

def get_db_connection():
    """Get database connection with row factory for dict-like access"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def create_plant(plant_data: Dict) -> int:
    """Create a new plant record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Generate slug from name if not provided
    if 'slug' not in plant_data:
        plant_data['slug'] = plant_data['name'].lower().replace(' ', '-').replace('_', '-')
    
    # Set timestamps
    now = datetime.utcnow().isoformat() + 'Z'
    plant_data['created_at'] = now
    plant_data['updated_at'] = now
    
    # Convert lists to JSON strings
    if 'categories' in plant_data and isinstance(plant_data['categories'], list):
        plant_data['categories'] = json.dumps(plant_data['categories'])
    if 'images' in plant_data and isinstance(plant_data['images'], list):
        plant_data['images'] = json.dumps(plant_data['images'])
    
    try:
        cursor.execute('''
            INSERT INTO plants (slug, name, latin, categories, light, water, 
                              turtle_interaction, pot_size_gal, seasonality, 
                              notes, images, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            plant_data.get('slug'),
            plant_data.get('name'),
            plant_data.get('latin'),
            plant_data.get('categories'),
            plant_data.get('light'),
            plant_data.get('water'),
            plant_data.get('turtle_interaction'),
            plant_data.get('pot_size_gal'),
            plant_data.get('seasonality'),
            plant_data.get('notes'),
            plant_data.get('images'),
            plant_data.get('created_at'),
            plant_data.get('updated_at')
        ))
        
        plant_id = cursor.lastrowid
        conn.commit()
        return plant_id
        
    except sqlite3.IntegrityError as e:
        raise ValueError(f"Plant with slug '{plant_data.get('slug')}' already exists") from e
    finally:
        conn.close()

def get_plant_by_id(plant_id: int) -> Optional[Dict]:
    """Get a plant by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM plants WHERE id = ?', (plant_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        plant = dict(row)
        # Parse JSON fields
        if plant['categories']:
            try:
                plant['categories'] = json.loads(plant['categories'])
            except json.JSONDecodeError:
                plant['categories'] = []
        if plant['images']:
            try:
                plant['images'] = json.loads(plant['images'])
            except json.JSONDecodeError:
                plant['images'] = []
        return plant
    return None

def get_plant_by_slug(slug: str) -> Optional[Dict]:
    """Get a plant by slug"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM plants WHERE slug = ?', (slug,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        plant = dict(row)
        # Parse JSON fields
        if plant['categories']:
            try:
                plant['categories'] = json.loads(plant['categories'])
            except json.JSONDecodeError:
                plant['categories'] = []
        if plant['images']:
            try:
                plant['images'] = json.loads(plant['images'])
            except json.JSONDecodeError:
                plant['images'] = []
        return plant
    return None

def get_all_plants() -> List[Dict]:
    """Get all plants"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM plants ORDER BY name')
    rows = cursor.fetchall()
    conn.close()
    
    plants = []
    for row in rows:
        plant = dict(row)
        # Parse JSON fields
        if plant['categories']:
            try:
                plant['categories'] = json.loads(plant['categories'])
            except json.JSONDecodeError:
                plant['categories'] = []
        if plant['images']:
            try:
                plant['images'] = json.loads(plant['images'])
            except json.JSONDecodeError:
                plant['images'] = []
        plants.append(plant)
    
    return plants

def update_plant(plant_id: int, plant_data: Dict) -> bool:
    """Update a plant record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Set updated timestamp
    plant_data['updated_at'] = datetime.utcnow().isoformat() + 'Z'
    
    # Convert lists to JSON strings
    if 'categories' in plant_data and isinstance(plant_data['categories'], list):
        plant_data['categories'] = json.dumps(plant_data['categories'])
    if 'images' in plant_data and isinstance(plant_data['images'], list):
        plant_data['images'] = json.dumps(plant_data['images'])
    
    # Build dynamic update query
    fields = []
    values = []
    for key, value in plant_data.items():
        if key != 'id':  # Don't update ID
            fields.append(f"{key} = ?")
            values.append(value)
    
    if not fields:
        conn.close()
        return False
    
    values.append(plant_id)
    query = f"UPDATE plants SET {', '.join(fields)} WHERE id = ?"
    
    cursor.execute(query, values)
    rows_affected = cursor.rowcount
    conn.commit()
    conn.close()
    
    return rows_affected > 0

def delete_plant(plant_id: int) -> bool:
    """Delete a plant record"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Delete associated events first
    cursor.execute('DELETE FROM events WHERE plant_id = ?', (plant_id,))
    
    # Delete the plant
    cursor.execute('DELETE FROM plants WHERE id = ?', (plant_id,))
    rows_affected = cursor.rowcount
    
    conn.commit()
    conn.close()
    
    return rows_affected > 0

def log_event(plant_id: int, event_type: str, description: str = None, event_date: str = None) -> int:
    """Log an event for a plant"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    if not event_date:
        event_date = datetime.utcnow().isoformat() + 'Z'
    
    created_at = datetime.utcnow().isoformat() + 'Z'
    
    cursor.execute('''
        INSERT INTO events (plant_id, event_type, description, event_date, created_at)
        VALUES (?, ?, ?, ?, ?)
    ''', (plant_id, event_type, description, event_date, created_at))
    
    event_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return event_id

def get_plant_events(plant_id: int) -> List[Dict]:
    """Get all events for a plant"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM events 
        WHERE plant_id = ? 
        ORDER BY event_date DESC
    ''', (plant_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]

def get_recent_events(limit: int = 10) -> List[Dict]:
    """Get recent events across all plants"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT e.*, p.name as plant_name, p.slug as plant_slug
        FROM events e
        JOIN plants p ON e.plant_id = p.id
        ORDER BY e.event_date DESC
        LIMIT ?
    ''', (limit,))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]