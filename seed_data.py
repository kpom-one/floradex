#!/usr/bin/env python3
"""
Seed the database with sample plant records for testing
"""

from app import init_db
from db_utils import create_plant, log_event

def seed_plants():
    """Add sample plant records"""
    
    # Initialize database first
    init_db()
    
    plants = [
        {
            'slug': 'creeping-thyme',
            'name': 'Creeping Thyme',
            'latin': 'Thymus serpyllum',
            'categories': ['ground', 'herb'],
            'light': 'partial-shade',
            'water': 'moderate',
            'turtle_interaction': 'grazes',
            'pot_size_gal': 3,
            'seasonality': 'evergreen',
            'notes': 'Fragrant, walkable. Avoid overwatering.',
            'images': ['/images/plants/thyme-creeping-1.jpg', '/images/plants/thyme-creeping-2.jpg']
        },
        {
            'slug': 'spider-plant',
            'name': 'Spider Plant',
            'latin': 'Chlorophytum comosum',
            'categories': ['houseplant', 'hanging'],
            'light': 'partial-sun',
            'water': 'moderate',
            'turtle_interaction': 'ignores',
            'pot_size_gal': 1,
            'seasonality': 'evergreen',
            'notes': 'Easy care, produces plantlets. Great for beginners.',
            'images': ['/images/plants/spider-plant-1.jpg']
        },
        {
            'slug': 'basil-sweet',
            'name': 'Sweet Basil',
            'latin': 'Ocimum basilicum',
            'categories': ['herb', 'culinary'],
            'light': 'full-sun',
            'water': 'moderate',
            'turtle_interaction': 'grazes',
            'pot_size_gal': 2,
            'seasonality': 'annual',
            'notes': 'Pinch flowers to keep leaves tender. Harvest regularly.',
            'images': ['/images/plants/basil-sweet-1.jpg']
        },
        {
            'slug': 'jade-plant',
            'name': 'Jade Plant',
            'latin': 'Crassula ovata',
            'categories': ['succulent', 'houseplant'],
            'light': 'full-sun',
            'water': 'low',
            'turtle_interaction': 'toxic',
            'pot_size_gal': 2,
            'seasonality': 'evergreen',
            'notes': 'Water deeply but infrequently. Can live for decades.',
            'images': ['/images/plants/jade-plant-1.jpg']
        },
        {
            'slug': 'lavender-english',
            'name': 'English Lavender',
            'latin': 'Lavandula angustifolia',
            'categories': ['herb', 'perennial', 'fragrant'],
            'light': 'full-sun',
            'water': 'low',
            'turtle_interaction': 'ignores',
            'pot_size_gal': 5,
            'seasonality': 'perennial',
            'notes': 'Drought tolerant once established. Prune after flowering.',
            'images': ['/images/plants/lavender-english-1.jpg', '/images/plants/lavender-english-2.jpg']
        }
    ]
    
    created_plants = []
    for plant_data in plants:
        try:
            plant_id = create_plant(plant_data)
            created_plants.append((plant_id, plant_data['name']))
            print(f"✅ Created plant: {plant_data['name']} (ID: {plant_id})")
        except ValueError as e:
            print(f"⚠️  Skipped {plant_data['name']}: {e}")
    
    # Add some sample events
    if created_plants:
        print("\nAdding sample events...")
        for plant_id, plant_name in created_plants[:3]:  # Add events for first 3 plants
            log_event(plant_id, 'watered', f'Initial watering after planting')
            log_event(plant_id, 'planted', f'Added {plant_name} to collection')
            print(f"✅ Added events for {plant_name}")
    
    print(f"\n🌱 Database seeded with {len(created_plants)} plants!")

if __name__ == '__main__':
    seed_plants()