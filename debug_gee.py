#!/usr/bin/env python
"""
Debug script to find the exact GEE project and show initialization details
"""

import os
import json
import ee
from pathlib import Path

print("=" * 70)
print("Google Earth Engine Debug Information")
print("=" * 70)

# Check credentials file
creds_path = Path.home() / '.config' / 'earthengine' / 'credentials'
print(f"\n1. Checking credentials file: {creds_path}")
if creds_path.exists():
    print("   ✓ Credentials file found")
    try:
        with open(creds_path, 'r') as f:
            creds = json.load(f)
            print(f"   Auth type: {creds.get('type', 'unknown')}")
            if 'project_id' in creds:
                print(f"   Project ID: {creds['project_id']}")
            else:
                print("   No project_id in credentials")
    except Exception as e:
        print(f"   Error reading credentials: {e}")
else:
    print(f"   ✗ Credentials file not found at {creds_path}")

# Try authenticating
print("\n2. Attempting authentication...")
try:
    ee.Authenticate()
    print("   ✓ Authentication successful")
except Exception as e:
    print(f"   ✗ Authentication failed: {e}")

# Try initialization with different methods
print("\n3. Attempting GEE initialization...")

# Method 1: Without project
print("   Method 1: ee.Initialize() - no project")
try:
    ee.Initialize()
    print("   ✓ Success!")
except Exception as e:
    print(f"   ✗ Failed: {e}")

# Method 2: With project from credentials
print("   Method 2: With project from credentials")
try:
    ee.Reset()
    if 'creds' in locals() and 'project_id' in creds:
        ee.Initialize(project=creds['project_id'])
        print(f"   ✓ Success with project: {creds['project_id']}")
    else:
        print("   Skipped - no project_id in credentials")
except Exception as e:
    print(f"   ✗ Failed: {e}")

# Method 3: Get available projects from Google
print("   Method 3: List available projects from Google Cloud")
try:
    from google.auth import default
    creds, project = default()
    print(f"   Default project from Google: {project}")
    if project:
        ee.Reset()
        ee.Initialize(project=project)
        print(f"   ✓ Success with default project: {project}")
except Exception as e:
    print(f"   Error: {e}")

# Test if we can access datasets
print("\n4. Testing data access...")
try:
    ee.Initialize()
    
    # Test Sentinel-2
    print("   Testing Sentinel-2 access...")
    s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').limit(1)
    count = s2.size().getInfo()
    print(f"   ✓ Sentinel-2 accessible (found {count} images)")
    
    # Test MODIS
    print("   Testing MODIS access...")
    modis = ee.ImageCollection('MODIS/061/MOD11A2').limit(1)
    count = modis.size().getInfo()
    print(f"   ✓ MODIS accessible (found {count} images)")
    
    # Test CHIRPS
    print("   Testing CHIRPS access...")
    chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD').limit(1)
    count = chirps.size().getInfo()
    print(f"   ✓ CHIRPS accessible (found {count} images)")
    
    print("\n" + "=" * 70)
    print("✓ ALL TESTS PASSED - GEE IS WORKING!")
    print("=" * 70)
    
except Exception as e:
    print(f"   ✗ Data access failed: {e}")
    print("\n" + "=" * 70)
    print("✗ GEE is not working properly")
    print("=" * 70)

print("\nNEXT STEPS:")
print("1. If you see errors above, try running: python setup_gee_project.py")
print("2. Or visit: https://code.earthengine.google.com/")
print("3. Once fixed, restart Django: python manage.py runserver")
print("4. Then run analysis again - it will use REAL satellite data!")
