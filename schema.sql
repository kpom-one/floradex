-- Floradex Database Schema
-- SQLite schema for plant database with events/logs

-- Plants table with validation constraints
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
    images TEXT,  -- JSON array of image paths
    created_at TEXT,
    updated_at TEXT
);

-- Events/logs table for tracking plant activities
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plant_id INTEGER,
    event_type TEXT NOT NULL,  -- e.g., 'watered', 'fertilized', 'pruned', 'repotted'
    description TEXT,
    event_date TEXT NOT NULL,
    created_at TEXT,
    FOREIGN KEY (plant_id) REFERENCES plants (id)
);

-- Indexes for better performance
CREATE INDEX IF NOT EXISTS idx_plants_slug ON plants(slug);
CREATE INDEX IF NOT EXISTS idx_plants_name ON plants(name);
CREATE INDEX IF NOT EXISTS idx_events_plant_id ON events(plant_id);
CREATE INDEX IF NOT EXISTS idx_events_date ON events(event_date);
CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type);