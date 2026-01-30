#!/usr/bin/env python
"""
Final solution: Set GEE project using credentials and verify it works
Run this AFTER you've created a Google Cloud project
"""

import os
import json
from pathlib import Path
import sys

print("=" * 70)
print("Google Earth Engine - Final Configuration")
print("=" * 70)

# Step 1: Find the credentials
creds_dir = Path.home() / '.config' / 'earthengine'
creds_file = creds_dir / 'credentials'

print(f"\nChecking for credentials at: {creds_file}")

if not creds_file.exists():
    print("✗ Credentials file not found!")
    print("\nYou need to authenticate first:")
    print("  Run: python -m earthengine authenticate")
    print("  Then re-run this script")
    sys.exit(1)

print("✓ Credentials file found!")

# Step 2: Check what's in the credentials
try:
    with open(creds_file, 'r') as f:
        creds_data = json.load(f)
        project_id = creds_data.get('project_id')
        print(f"\nProject ID in credentials: {project_id}")
        
        if not project_id or project_id == '':
            print("⚠ Project ID is empty!")
            print("\nYou need to create a Google Cloud project:")
            print("  1. Go to: https://code.earthengine.google.com/")
            print("  2. Click the gear icon (settings)")
            print("  3. Click 'Projects'")
            print("  4. Create a new project")
            print("  5. Run this script again")
            sys.exit(1)
            
except Exception as e:
    print(f"✗ Error reading credentials: {e}")
    sys.exit(1)

# Step 3: Try to initialize with the project
print(f"\nTesting GEE with project: {project_id}")

try:
    import ee
    ee.Initialize(project=project_id)
    print("✓ GEE initialized successfully!")
    
    # Test Sentinel-2
    print("\nTesting Sentinel-2 access...")
    s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').limit(1)
    count = s2.size().getInfo()
    print(f"✓ Sentinel-2 accessible ({count} sample images)")
    
    print("\n" + "=" * 70)
    print("✓ SUCCESS! GEE is now properly configured!")
    print("=" * 70)
    print("\nYou can now:")
    print("  1. Restart Django: python manage.py runserver")
    print("  2. Run an analysis on your project")
    print("  3. See REAL satellite data instead of fallback data!")
    
except Exception as e:
    error_msg = str(e)
    print(f"✗ Error: {error_msg}")
    
    if "no project found" in error_msg.lower():
        print("\n⚠ Project not found or not properly configured")
        print("\nSolutions:")
        print("  1. Visit: https://code.earthengine.google.com/")
        print("  2. Make sure you see the Code Editor")
        print("  3. If you see an error, accept the terms and create a project")
        print("  4. Run this script again")
    else:
        print("\nContact support with the error above")
    sys.exit(1)
