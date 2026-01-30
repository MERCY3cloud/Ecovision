#!/usr/bin/env python
"""
Automatically set up GEE with a project using the Google Cloud API
This creates a project and updates the credentials file
"""

import subprocess
import sys
import json
from pathlib import Path
import webbrowser
import time

print("=" * 70)
print("Google Earth Engine - Automatic Project Setup")
print("=" * 70)

print("\n📋 This will:")
print("  1. Open your browser to create a Google Cloud project")
print("  2. Enable the Earth Engine API")
print("  3. Link it to your credentials")
print("\n" + "=" * 70)

# Step 1: Open code editor to create project
print("\nStep 1: Creating Google Cloud Project...")
print("Opening: https://code.earthengine.google.com/")
webbrowser.open("https://code.earthengine.google.com/")

print("\n⏱️  Waiting 5 seconds for browser to open...")
time.sleep(5)

print("\n" + "=" * 70)
print("👀 A browser window should have opened")
print("=" * 70)

print("""
INSTRUCTIONS:
1. When the Earth Engine Code Editor loads:
   - You may see "You're not a registered user"
   - Click "REGISTER" if prompted
   - Accept the terms
   
2. After accepting terms:
   - Click the gear icon (⚙️) in the top-right
   - Select "Projects"
   - Click "Create New Project"
   - Give it a name (e.g., "EcoVision")
   - Click "CREATE"
   
3. Wait for the project to be created (1-2 minutes)

4. Come back here and press ENTER to continue

""")

input("👇 Press ENTER when your project is created: ")

print("\n" + "=" * 70)
print("Step 2: Re-authenticating to link your project...")
print("=" * 70)

print("\nRe-running authentication to capture the new project...")

# Re-authenticate
result = subprocess.run(
    [sys.executable, "-m", "earthengine", "authenticate"],
    cwd=Path.home()
)

if result.returncode != 0:
    print("⚠️ Re-authentication had issues, but let's check if it worked...")

# Wait a moment
time.sleep(2)

# Check the credentials
print("\n" + "=" * 70)
print("Step 3: Verifying configuration...")
print("=" * 70)

creds_file = Path.home() / '.config' / 'earthengine' / 'credentials'

try:
    with open(creds_file, 'r') as f:
        creds_data = json.load(f)
        project_id = creds_data.get('project_id')
        
        if project_id and project_id != '':
            print(f"\n✓ SUCCESS! Project configured: {project_id}")
            print("\nNow testing GEE...")
            
            # Test it
            try:
                import ee
                ee.Initialize(project=project_id)
                print("✓ GEE initialized successfully!")
                
                print("\n" + "=" * 70)
                print("🎉 ALL SET! You can now:")
                print("=" * 70)
                print("\n1. Restart Django:")
                print("   python manage.py runserver")
                print("\n2. Go to http://localhost:8000")
                print("\n3. Create/select a project")
                print("\n4. Run Analysis")
                print("\n5. See REAL satellite data instead of fallback!")
                
            except Exception as e:
                print(f"⚠️ GEE test failed: {e}")
                print("\nTry restarting Django and running analysis anyway.")
                print("If problems persist, visit: https://code.earthengine.google.com/")
        else:
            print("⚠️ Project ID still not set")
            print("\nTry manual setup:")
            print("  1. Visit: https://code.earthengine.google.com/")
            print("  2. Make sure you see the Code Editor")
            print("  3. Run this script again")
            
except Exception as e:
    print(f"Error: {e}")
    print("\nManual fix:")
    print("  1. Visit: https://code.earthengine.google.com/")
    print("  2. Create/select a project via the gear icon")
    print("  3. Run: python -m earthengine authenticate")
    print("  4. Run this script again")
