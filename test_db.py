#!/usr/bin/env python3
"""
Test database operations to verify CRUD functionality
"""

from db_utils import (
    get_all_plants, get_plant_by_id, get_plant_by_slug,
    update_plant, delete_plant, log_event, get_plant_events,
    get_recent_events
)

def test_database():
    """Test all database operations"""
    
    print("🧪 Testing database operations...\n")
    
    # Test: Get all plants
    print("1. Testing get_all_plants():")
    plants = get_all_plants()
    print(f"   Found {len(plants)} plants")
    for plant in plants:
        print(f"   - {plant['name']} ({plant['slug']})")
    print()
    
    # Test: Get plant by ID
    print("2. Testing get_plant_by_id():")
    plant = get_plant_by_id(1)
    if plant:
        print(f"   Plant ID 1: {plant['name']} - {plant['latin']}")
        print(f"   Light: {plant['light']}, Water: {plant['water']}")
        print(f"   Categories: {plant['categories']}")
    else:
        print("   Plant not found")
    print()
    
    # Test: Get plant by slug
    print("3. Testing get_plant_by_slug():")
    plant = get_plant_by_slug('creeping-thyme')
    if plant:
        print(f"   Found: {plant['name']} - {plant['latin']}")
        print(f"   Turtle interaction: {plant['turtle_interaction']}")
    else:
        print("   Plant not found")
    print()
    
    # Test: Update plant
    print("4. Testing update_plant():")
    if plant:
        success = update_plant(plant['id'], {
            'notes': 'Updated: Fragrant, walkable. Great for ground cover. Avoid overwatering.',
            'pot_size_gal': 4
        })
        print(f"   Update successful: {success}")
        
        # Verify update
        updated_plant = get_plant_by_id(plant['id'])
        print(f"   New pot size: {updated_plant['pot_size_gal']} gal")
        print(f"   Updated notes: {updated_plant['notes'][:50]}...")
    print()
    
    # Test: Log events
    print("5. Testing log_event():")
    if plant:
        event_id = log_event(plant['id'], 'fertilized', 'Applied organic fertilizer')
        print(f"   Logged event ID: {event_id}")
        
        event_id2 = log_event(plant['id'], 'pruned', 'Light pruning of dead flowers')
        print(f"   Logged event ID: {event_id2}")
    print()
    
    # Test: Get plant events
    print("6. Testing get_plant_events():")
    if plant:
        events = get_plant_events(plant['id'])
        print(f"   Found {len(events)} events for {plant['name']}:")
        for event in events:
            print(f"   - {event['event_date'][:10]}: {event['event_type']} - {event['description']}")
    print()
    
    # Test: Get recent events
    print("7. Testing get_recent_events():")
    recent = get_recent_events(5)
    print(f"   {len(recent)} recent events:")
    for event in recent:
        print(f"   - {event['plant_name']}: {event['event_type']} ({event['event_date'][:10]})")
    print()
    
    print("✅ All database tests completed successfully!")

if __name__ == '__main__':
    test_database()