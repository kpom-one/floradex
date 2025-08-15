#!/usr/bin/env python3
"""
Verify API routes are properly defined (without running server)
"""

from app import app

def verify_api_routes():
    """Check that all required API routes are defined"""
    
    print("🔍 Verifying API routes are defined...\n")
    
    required_routes = [
        ('GET', '/api/plants'),
        ('GET', '/api/plants/<int:plant_id>'),
        ('POST', '/api/plants'),
        ('PUT', '/api/plants/<int:plant_id>'),
        ('DELETE', '/api/plants/<int:plant_id>'),
        ('POST', '/api/plants/<int:plant_id>/events'),
        ('POST', '/api/upload'),
        ('GET', '/images/plants/<filename>')
    ]
    
    # Get all routes from Flask app
    routes = []
    for rule in app.url_map.iter_rules():
        methods = [m for m in rule.methods if m not in ['HEAD', 'OPTIONS']]
        for method in methods:
            routes.append((method, rule.rule))
    
    print("📋 Found routes:")
    for method, rule in sorted(routes):
        if '/api/' in rule or '/images/' in rule:
            print(f"   {method:6} {rule}")
    print()
    
    # Check required routes
    missing = []
    for req_method, req_rule in required_routes:
        found = False
        for method, rule in routes:
            # Handle parameterized routes
            if req_rule == rule or (
                '<int:plant_id>' in req_rule and 
                rule.replace('<int:plant_id>', '<int:plant_id>') == req_rule
            ) or (
                '<filename>' in req_rule and
                rule.replace('<filename>', '<filename>') == req_rule
            ):
                if method == req_method:
                    found = True
                    break
        
        if found:
            print(f"✅ {req_method:6} {req_rule}")
        else:
            print(f"❌ {req_method:6} {req_rule}")
            missing.append((req_method, req_rule))
    
    if missing:
        print(f"\n❌ Missing {len(missing)} required routes")
        return False
    else:
        print(f"\n✅ All {len(required_routes)} required API routes are defined!")
        return True

def verify_functions():
    """Verify key functions exist"""
    
    print("\n🔍 Verifying API functions...\n")
    
    required_functions = [
        'api_get_plants',
        'api_get_plant', 
        'api_create_plant',
        'api_update_plant',
        'api_delete_plant',
        'api_log_event',
        'api_upload_image',
        'serve_plant_image'
    ]
    
    for func_name in required_functions:
        if hasattr(app.view_functions, func_name) or func_name in [f.__name__ for f in app.view_functions.values()]:
            print(f"✅ {func_name}")
        else:
            print(f"❌ {func_name}")

if __name__ == '__main__':
    success = verify_api_routes()
    verify_functions()
    
    if success:
        print("\n🎉 T002 API implementation is complete!")
        print("\n📝 API Endpoints Ready:")
        print("   • GET    /api/plants - List plants with search")
        print("   • GET    /api/plants/:id - Get single plant")
        print("   • POST   /api/plants - Create plant")
        print("   • PUT    /api/plants/:id - Update plant") 
        print("   • DELETE /api/plants/:id - Delete plant")
        print("   • POST   /api/plants/:id/events - Log events")
        print("   • POST   /api/upload - Upload images")
        print("   • GET    /images/plants/:filename - Serve images")
    else:
        print("\n❌ API implementation incomplete")