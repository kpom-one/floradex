#!/usr/bin/env python3
"""
Build script for Render deployment
Initializes database on first deployment
"""

from database import init_database

if __name__ == '__main__':
    print("Initializing database...")
    init_database()
    print("Database initialization complete!")