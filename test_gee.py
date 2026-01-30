#!/usr/bin/env python
"""
Google Earth Engine Authentication Test Script
Run this to verify GEE is properly set up and authenticate if needed
"""

import os
import sys
import ee

def test_gee_authentication():
    """Test if Google Earth Engine is properly authenticated"""
    
    print("=" * 70)
    print("Google Earth Engine Authentication & Setup Test")
    print("=" * 70)
    
    # Check if earthengine-api is installed
    try:
        import ee
        print("✓ earthengine-api is installed")
    except ImportError:
        print("✗ earthengine-api not found")
        print("  Install with: pip install earthengine-api")
        return False
    
    # Check authentication status
    print("\nChecking authentication status...")
    creds_path = os.path.expanduser('~/.config/earthengine/credentials')
    if os.path.exists(creds_path):
        print("✓ GEE credentials file found")
    else:
        print("✗ GEE credentials not found")
        print("\nYou must authenticate first!")
        print("  Run: python -m earthengine authenticate")
        print("  Then come back to this script")
        return False
    
    # Try to initialize GEE
    print("\nAttempting to initialize Google Earth Engine...")
    try:
        # Try common project names
        projects_to_try = ['ee-ecovisioner', 'earthengine-legacy', 'ee-default-project']
        initialized = False
        
        for project in projects_to_try:
            try:
                ee.Initialize(project=project)
                print(f"✓ GEE initialized with project: {project}")
                initialized = True
                break
            except:
                continue
        
        if not initialized:
            # Try without project
            try:
                ee.Initialize()
                print("✓ GEE initialized!")
            except:
                # Try high volume endpoint
                print("  Trying high-volume endpoint...")
                ee.Initialize(opt_url='https://earthengine-highvolume.googleapis.com')
                print("✓ GEE initialized with high-volume endpoint!")
            
    except Exception as e:
        print(f"✗ GEE initialization failed: {e}")
        print("\nTo fix this:")
        print("  1. Run: python setup_gee_project.py")
        print("  2. This will open the Cloud Console to create a project")
        print("  3. Then come back and run this test again")
        return False
    
    print("\n" + "-" * 70)
    print("Testing Real Data Access")
    print("-" * 70)
    
    # Test Sentinel-2 with actual query
    print("\n1. Testing Sentinel-2 real imagery...")
    try:
        # Query for real Sentinel-2 data in a known good area (Brazil)
        geometry = ee.Geometry.Rectangle([-60.5, -3.5, -59.5, -2.5])
        collection = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
                     .filterBounds(geometry)
                     .filterDate('2024-01-01', '2024-12-31')
                     .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)))
        
        image_count = collection.size().getInfo()
        print(f"   Found {image_count} Sentinel-2 images for sample location")
        
        if image_count > 0:
            # Calculate NDVI on first image
            first = collection.first()
            ndvi = first.select('B8').subtract(first.select('B4')).divide(
                first.select('B8').add(first.select('B4')))
            
            stats = ndvi.reduceRegion(ee.Reducer.mean(), geometry, 30).getInfo()
            ndvi_mean = stats.get('B8', None)
            
            if ndvi_mean is not None:
                print(f"   ✓ Successfully calculated NDVI: {ndvi_mean:.3f}")
                print(f"   This is REAL satellite data!")
            else:
                print("   ✗ Could not extract NDVI value")
                return False
        else:
            print("   ✗ No Sentinel-2 images found for test area")
            print("     (Try different dates or location)")
            return False
            
    except Exception as e:
        print(f"   ✗ Sentinel-2 test failed: {e}")
        return False
    
    # Test MODIS temperature
    print("\n2. Testing MODIS temperature real data...")
    try:
        geometry = ee.Geometry.Rectangle([-60.5, -3.5, -59.5, -2.5])
        collection = (ee.ImageCollection('MODIS/061/MOD11A2')
                     .filterBounds(geometry)
                     .filterDate('2024-01-01', '2024-12-31'))
        
        image_count = collection.size().getInfo()
        print(f"   Found {image_count} MODIS temperature records")
        
        if image_count > 0:
            temp = collection.median().select('LST_Day_1km')
            stats = temp.reduceRegion(ee.Reducer.mean(), geometry, 1000).getInfo()
            temp_value = stats.get('LST_Day_1km', None)
            
            if temp_value is not None:
                temp_c = (temp_value * 0.02) - 273.15
                print(f"   ✓ Successfully retrieved temperature: {temp_c:.1f}°C")
                print(f"   This is REAL satellite data!")
            else:
                print("   ✗ Could not extract temperature value")
        else:
            print("   ✗ No MODIS data found")
            return False
            
    except Exception as e:
        print(f"   ✗ MODIS test failed: {e}")
        return False
    
    # Test CHIRPS rainfall
    print("\n3. Testing CHIRPS rainfall real data...")
    try:
        geometry = ee.Geometry.Rectangle([-60.5, -3.5, -59.5, -2.5])
        collection = (ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD')
                     .filterBounds(geometry)
                     .filterDate('2024-01-01', '2024-03-31'))
        
        image_count = collection.size().getInfo()
        print(f"   Found {image_count} CHIRPS rainfall records")
        
        if image_count > 0:
            rainfall = collection.sum().select('precipitation')
            stats = rainfall.reduceRegion(ee.Reducer.mean(), geometry, 5000).getInfo()
            rain_value = stats.get('precipitation', None)
            
            if rain_value is not None:
                print(f"   ✓ Successfully retrieved rainfall: {rain_value:.1f}mm")
                print(f"   This is REAL satellite data!")
            else:
                print("   ✗ Could not extract rainfall value")
        else:
            print("   ✗ No CHIRPS data found")
            return False
            
    except Exception as e:
        print(f"   ✗ CHIRPS test failed: {e}")
        return False
    
    print("\n" + "=" * 70)
    print("✓ ALL TESTS PASSED! GEE IS READY FOR REAL DATA!")
    print("=" * 70)
    print("\nNext steps:")
    print("  1. Start Django: python manage.py runserver")
    print("  2. Go to http://localhost:8000")
    print("  3. Login and create a new project")
    print("  4. Go to Analysis tab")
    print("  5. Click 'Run Analysis' - it will fetch REAL satellite data!")
    print("\nYou will see values change based on:")
    print("  • Location (different regions = different vegetation/rainfall)")
    print("  • Date range (seasonal variations)")
    print("  • Current satellite coverage (Sentinel-2 every 5 days)")
    print("=" * 70)
    
    return True

if __name__ == '__main__':
    success = test_gee_authentication()
    sys.exit(0 if success else 1)
