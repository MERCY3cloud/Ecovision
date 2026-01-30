#!/usr/bin/env python
"""
Setup GEE using the Google Cloud credentials file
"""

import json
import shutil
from pathlib import Path
import sys

print("=" * 70)
print("Setting up Google Earth Engine with Credentials File")
print("=" * 70)

# Source credentials file
source_file = Path(r"C:\Users\ADMIN\Downloads\client_secret_891574872511-1j1pgcqqtqq1f2s8h2oqf76h9468jc7t.apps.googleusercontent.com.json")

if not source_file.exists():
    print(f"✗ File not found: {source_file}")
    sys.exit(1)

print(f"\n✓ Found credentials file: {source_file}")

# Read the credentials
try:
    with open(source_file, 'r') as f:
        creds_data = json.load(f)
    print("✓ Successfully read credentials")
except Exception as e:
    print(f"✗ Error reading credentials: {e}")
    sys.exit(1)

# Check what type of credentials these are
if 'web' in creds_data:
    print("\n📋 Credentials type: OAuth2 Web Application")
    web_config = creds_data['web']
    project_id = web_config.get('project_id', '')
    client_id = web_config.get('client_id', '')
    print(f"   Project: {project_id}")
    print(f"   Client: {client_id}")
elif 'installed' in creds_data:
    print("\n📋 Credentials type: OAuth2 Desktop Application")
    installed_config = creds_data['installed']
    client_id = installed_config.get('client_id', '')
    print(f"   Client: {client_id}")
elif 'type' in creds_data:
    print(f"\n📋 Credentials type: {creds_data['type']}")
    project_id = creds_data.get('project_id', '')
    print(f"   Project: {project_id}")
else:
    print("\n⚠️ Unknown credentials format")

# Create credentials directory
creds_dir = Path.home() / '.config' / 'earthengine'
creds_dir.mkdir(parents=True, exist_ok=True)

# Save as Earth Engine credentials
dest_file = creds_dir / 'credentials'

print(f"\nSaving to: {dest_file}")

try:
    # Copy the file
    shutil.copy(source_file, dest_file)
    print("✓ Credentials file saved!")
except Exception as e:
    print(f"✗ Error saving credentials: {e}")
    sys.exit(1)

# Verify
print("\nVerifying setup...")

try:
    import ee
    
    # First, just check if we can load the module
    print("✓ earthengine-api module loaded")
    
    # Try to initialize
    print("\nAttempting to initialize GEE...")
    ee.Initialize()
    print("✓ GEE initialized successfully!")
    
    # Test data access
    print("\nTesting data access...")
    
    try:
        s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').limit(1)
        count = s2.size().getInfo()
        print(f"✓ Sentinel-2 accessible")
    except Exception as e:
        print(f"⚠️ Sentinel-2 error: {str(e)[:80]}")
    
    try:
        modis = ee.ImageCollection('MODIS/061/MOD11A2').limit(1)
        count = modis.size().getInfo()
        print(f"✓ MODIS accessible")
    except Exception as e:
        print(f"⚠️ MODIS error: {str(e)[:80]}")
    
    print("\n" + "=" * 70)
    print("✓ SUCCESS! GEE is configured!")
    print("=" * 70)
    print("\nNow:")
    print("1. Restart Django server:")
    print("   python manage.py runserver")
    print("\n2. Create a project in the web interface")
    print("\n3. Run Analysis")
    print("\n4. You should see REAL satellite data!")
    
except Exception as e:
    error_str = str(e)
    print(f"\n✗ Error: {error_str}")
    
    if "no project found" in error_str.lower():
        print("\nThe credentials file doesn't have a project_id yet.")
        print("You need to:")
        print("  1. Go to: https://code.earthengine.google.com/")
        print("  2. Accept the terms (if prompted)")
        print("  3. Create a new project via the gear icon")
        print("  4. Re-authenticate: python -m earthengine authenticate")
        print("  5. Run this script again")
    else:
        print("\nTry:")
        print("  1. Re-authenticate: python -m earthengine authenticate")
        print("  2. Visit: https://code.earthengine.google.com/")
        print("  3. Create a project")
        print("  4. Run this script again")
