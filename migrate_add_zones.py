#!/usr/bin/env python3
"""
Migration script to add zones table and zone_id to plants table
"""

import sqlite3
import os
import json
from datetime import datetime

DATABASE_PATH = 'database/plants.db'

def migrate_add_zones():
    """Add zones table and zone_id column to plants table"""
    
    # Check if database exists
    if not os.path.exists(DATABASE_PATH):
        print("❌ Database not found. Please create the database first.")
        return False
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if zones table already exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='zones'")
        zones_table_exists = cursor.fetchone() is not None
        
        if not zones_table_exists:
            print("🔄 Creating zones table...")
            cursor.execute('''
                CREATE TABLE zones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slug TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    notes TEXT,
                    images TEXT,
                    created_at TEXT,
                    updated_at TEXT
                )
            ''')
            print("✅ Created zones table")
        else:
            print("✅ Zones table already exists")
        
        # Check if zone_id column exists in plants table
        cursor.execute("PRAGMA table_info(plants)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'zone_id' not in columns:
            print("🔄 Adding zone_id column to plants table...")
            cursor.execute('''
                ALTER TABLE plants 
                ADD COLUMN zone_id INTEGER REFERENCES zones(id)
            ''')
            print("✅ Added zone_id column to plants table")
        else:
            print("✅ zone_id column already exists in plants table")
        
        # Create sample zones if zones table is empty
        cursor.execute("SELECT COUNT(*) FROM zones")
        zone_count = cursor.fetchone()[0]
        
        if zone_count == 0:
            print("🔄 Creating sample zones...")
            now = datetime.utcnow().isoformat() + 'Z'
            
            sample_zones = [
                {
                    'slug': 'front-yard',
                    'name': 'Front Yard',
                    'description': 'The front garden area visible from the street',
                    'notes': 'Gets morning sun, visible to neighbors. Focus on curb appeal plants.',
                    'images': '[]'
                },
                {
                    'slug': 'back-garden',
                    'name': 'Back Garden',
                    'description': 'Main backyard garden space',
                    'notes': 'Full sun to partial shade. Good soil drainage. Main vegetable and flower area.',
                    'images': '[]'
                },
                {
                    'slug': 'indoor-plants',
                    'name': 'Indoor Plants',
                    'description': 'Houseplants and indoor growing areas',
                    'notes': 'Varying light conditions. Monitor humidity and watering carefully.',
                    'images': '[]'
                },
                {
                    'slug': 'patio-containers',
                    'name': 'Patio Containers',
                    'description': 'Container plants on patios and decks',
                    'notes': 'Portable planters. Need frequent watering. Easy to rearrange.',
                    'images': '[]'
                }
            ]
            
            for zone in sample_zones:
                cursor.execute('''
                    INSERT INTO zones (slug, name, description, notes, images, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    zone['slug'],
                    zone['name'],
                    zone['description'],
                    zone['notes'],
                    zone['images'],
                    now,
                    now
                ))
            
            print(f"✅ Created {len(sample_zones)} sample zones")
        else:
            print(f"✅ Found {zone_count} existing zones")
        
        conn.commit()
        
        # Verify tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"📊 Current tables: {', '.join(tables)}")
        
        # Show zones created
        cursor.execute("SELECT id, name FROM zones")
        zones = cursor.fetchall()
        if zones:
            print("🌱 Available zones:")
            for zone_id, zone_name in zones:
                print(f"   {zone_id}: {zone_name}")
        
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    print("🌱 Floradex Database Migration: Adding Zones")
    print("=" * 50)
    
    success = migrate_add_zones()
    
    if success:
        print("\n✅ Migration completed successfully!")
        print("🔄 You can now use zones in your plant organization.")
    else:
        print("\n❌ Migration failed!")
        print("💡 Please check the error messages above.")