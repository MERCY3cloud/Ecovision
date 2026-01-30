#!/usr/bin/env python
"""
Direct test of real satellite data fetching
Bypasses the web interface to test GEE directly
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, r'C:\Users\ADMIN\Desktop\EcoVision_AI')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from api.models import Project, Analysis
from api.views.analysis import calculate_comprehensive_analysis
from datetime import datetime, timedelta

print("=" * 70)
print("DIRECT SATELLITE DATA TEST")
print("=" * 70)

# Create a test project if it doesn't exist
project, created = Project.objects.get_or_create(
    id='test_real_data_project',
    defaults={
        'name': 'Real Data Test',
        'bounds': {
            'coordinates': [
                [-60.5, -3.5],
                [-59.5, -3.5],
                [-59.5, -2.5],
                [-60.5, -2.5],
                [-60.5, -3.5]
            ]
        },
        'description': 'Testing real satellite data'
    }
)

if created:
    print(f"✓ Created test project: {project.id}")
else:
    print(f"✓ Using existing project: {project.id}")

# Run analysis
print("\nFetching satellite data...")
print("-" * 70)

# Use recent dates
end_date = datetime.now().date().isoformat()
start_date = (datetime.now() - timedelta(days=30)).date().isoformat()

print(f"Date range: {start_date} to {end_date}")
print(f"Location: Brazil (Amazon region)")
print()

result = calculate_comprehensive_analysis(project, start_date, end_date)

print("-" * 70)
print("\n📊 RESULTS:")
print("-" * 70)

if result.get('fallback'):
    print("⚠️ FALLBACK DATA (not real)")
    print(f"   Reason: {result.get('reason')}")
else:
    print("✓ REAL SATELLITE DATA")

print(f"\nData Source: {result.get('data_source')}")
print(f"Analysis Date: {result.get('analysis_date')}")

if result.get('sentinel2_images'):
    print(f"Sentinel-2 Images Found: {result.get('sentinel2_images')}")

print("\n📈 VEGETATION INDICES:")
print(f"  NDVI (Normalized Difference): {result.get('ndvi', 0):.3f}")
print(f"  EVI  (Enhanced Vegetation):   {result.get('evi', 0):.3f}")
print(f"  Chlorophyll Index:            {result.get('chlorophyll_index', 0):.3f}")

print("\n💧 MOISTURE INDICES:")
print(f"  Plant Water Moisture (NDMI):  {result.get('plant_water_moisture', 0):.3f}")
print(f"  Soil Moisture Index (SAVI):   {result.get('soil_moisture_index', 0):.3f}")

print("\n🌍 ENVIRONMENTAL:")
print(f"  Ground Temperature:           {result.get('ground_temperature', 0):.1f}°C")
print(f"  Rainfall:                     {result.get('rainfall', 0):.1f}mm")

print("\n⭐ COMPOSITE METRICS:")
print(f"  Crop Greenness:               {result.get('crop_greenness', 0):.3f}")
print(f"  Health Score:                 {result.get('health_score', 0):.3f}")
print(f"  Tree Survival Rate:           {result.get('trees_survival_rate', 0):.3f}")

print("\n" + "=" * 70)

# Save to database
if result.get('success'):
    analysis = Analysis.objects.create(
        project=project,
        ndvi=result.get('ndvi', 0),
        evi=result.get('evi', 0),
        chlorophyll_index=result.get('chlorophyll_index', 0),
        plant_water_moisture=result.get('plant_water_moisture', 0),
        soil_moisture_index=result.get('soil_moisture_index', 0),
        crop_greenness=result.get('crop_greenness', 0),
        rainfall=result.get('rainfall', 0),
        ground_temperature=result.get('ground_temperature', 0),
        health_score=result.get('health_score', 0),
        trees_survival_rate=result.get('trees_survival_rate', 0)
    )
    print(f"\n✓ Analysis saved to database (ID: {analysis.id})")

print("\n✅ TEST COMPLETE!")
print("\nNow visit: http://localhost:8000/")
print("And create a real project to see the data on the dashboard!")
