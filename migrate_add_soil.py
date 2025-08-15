#!/usr/bin/env python3
"""
Migration script to add soil column to existing plants table
"""

import sqlite3
import os

DATABASE_PATH = 'database/plants.db'

def migrate_add_soil():
    """Add soil column to existing plants table"""
    
    # Check if database exists
    if not os.path.exists(DATABASE_PATH):
        print("❌ Database not found. Please create the database first.")
        return False
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    try:
        # Check if soil column already exists
        cursor.execute("PRAGMA table_info(plants)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'soil' in columns:
            print("✅ Soil column already exists in plants table")
            return True
        
        # Add soil column
        print("🔄 Adding soil column to plants table...")
        cursor.execute('''
            ALTER TABLE plants 
            ADD COLUMN soil TEXT CHECK (soil IN ('well-draining', 'moderate', 'retentive'))
        ''')
        
        conn.commit()
        print("✅ Successfully added soil column to plants table")
        
        # Verify the column was added
        cursor.execute("PRAGMA table_info(plants)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'soil' in columns:
            print("✅ Soil column verified in plants table")
            print(f"📊 Current columns: {', '.join(columns)}")
            return True
        else:
            print("❌ Failed to verify soil column addition")
            return False
            
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
        return False
    finally:
        conn.close()

if __name__ == '__main__':
    print("🌱 Floradex Database Migration: Adding Soil Column")
    print("=" * 50)
    
    success = migrate_add_soil()
    
    if success:
        print("\n✅ Migration completed successfully!")
        print("🔄 You can now use the soil field in your plants.")
    else:
        print("\n❌ Migration failed!")
        print("💡 Please check the error messages above.")