"""
Database connection and initialization module
Supports both SQLite (local dev) and PostgreSQL (production)
"""

import os
import sqlite3
from urllib.parse import urlparse

# Check if we have psycopg2 available
try:
    import psycopg2
    import psycopg2.extras
    HAS_POSTGRES = True
except ImportError:
    HAS_POSTGRES = False

def get_db_connection():
    """Get database connection based on environment"""
    database_url = os.environ.get('DATABASE_URL')
    
    if database_url and HAS_POSTGRES:
        # PostgreSQL connection for production
        # Handle both postgres:// and postgresql:// URLs
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        
        conn = psycopg2.connect(database_url)
        # Use RealDictCursor to get dict-like row access
        conn.cursor_factory = psycopg2.extras.RealDictCursor
        return conn, 'postgresql'
    else:
        # SQLite connection for local development and free tier
        os.makedirs('data', exist_ok=True)
        conn = sqlite3.connect('data/plants.db')
        conn.row_factory = sqlite3.Row
        return conn, 'sqlite'

def init_database():
    """Initialize database tables for both SQLite and PostgreSQL"""
    conn, db_type = get_db_connection()
    cursor = conn.cursor()
    
    if db_type == 'postgresql':
        # PostgreSQL schema
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plants (
                id SERIAL PRIMARY KEY,
                slug VARCHAR(255) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                latin VARCHAR(255),
                light VARCHAR(50) CHECK (light IN ('full-sun', 'partial-sun', 'partial-shade', 'shade')),
                water VARCHAR(50) CHECK (water IN ('low', 'moderate', 'high')),
                soil VARCHAR(50) CHECK (soil IN ('well-draining', 'moderate', 'retentive')),
                turtle_interaction VARCHAR(50) CHECK (turtle_interaction IN ('ignores', 'grazes', 'loves', 'toxic')),
                pot_size_gal INTEGER,
                seasonality VARCHAR(100),
                notes TEXT,
                images TEXT,
                zone_id INTEGER,
                created_at TIMESTAMP,
                updated_at TIMESTAMP,
                FOREIGN KEY (zone_id) REFERENCES zones (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS zones (
                id SERIAL PRIMARY KEY,
                slug VARCHAR(255) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                notes TEXT,
                images TEXT,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id SERIAL PRIMARY KEY,
                plant_id INTEGER,
                event_type VARCHAR(100) NOT NULL,
                description TEXT,
                event_date TIMESTAMP NOT NULL,
                created_at TIMESTAMP,
                FOREIGN KEY (plant_id) REFERENCES plants (id)
            )
        ''')
        
    else:
        # SQLite schema (existing)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS plants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                latin TEXT,
                light TEXT CHECK (light IN ('full-sun', 'partial-sun', 'partial-shade', 'shade')),
                water TEXT CHECK (water IN ('low', 'moderate', 'high')),
                soil TEXT CHECK (soil IN ('well-draining', 'moderate', 'retentive')),
                turtle_interaction TEXT CHECK (turtle_interaction IN ('ignores', 'grazes', 'loves', 'toxic')),
                pot_size_gal INTEGER,
                seasonality TEXT,
                notes TEXT,
                images TEXT,
                zone_id INTEGER,
                created_at TEXT,
                updated_at TEXT,
                FOREIGN KEY (zone_id) REFERENCES zones (id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS zones (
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
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plant_id INTEGER,
                event_type TEXT NOT NULL,
                description TEXT,
                event_date TEXT NOT NULL,
                created_at TEXT,
                FOREIGN KEY (plant_id) REFERENCES plants (id)
            )
        ''')
    
    conn.commit()
    conn.close()
    print(f"Database initialized successfully using {db_type}")

if __name__ == '__main__':
    init_database()