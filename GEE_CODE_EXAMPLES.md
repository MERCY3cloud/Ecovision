# Google Earth Engine Code Examples

This document contains practical code snippets for working with Google Earth Engine data. These are used in the EcoVision AI analysis pipeline.

## Basic GEE Setup

```python
import ee

# Initialize Google Earth Engine
ee.Initialize()

# Verify initialization
print("GEE is ready!")
```

## Sentinel-2 Data Access

### Getting Sentinel-2 Images for a Region

```python
# Define study area (as polygon coordinates)
coordinates = [
    [-73.9, 40.7],   # Bottom-left
    [-73.8, 40.7],   # Bottom-right
    [-73.8, 40.8],   # Top-right
    [-73.9, 40.8],   # Top-left
]

# Create geometry
geometry = ee.Geometry.Polygon(coordinates)

# Get Sentinel-2 images
s2_collection = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
                 .filterBounds(geometry)
                 .filterDate('2024-01-01', '2024-03-31')
                 .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)))

# Count images
image_count = s2_collection.size().getInfo()
print(f"Found {image_count} Sentinel-2 images")

# Get first image info
first_image = s2_collection.first().getInfo()
print(f"Image bands: {[b['id'] for b in first_image['bands']]}")
```

## Index Calculations

### NDVI (Normalized Difference Vegetation Index)

```python
def calculate_ndvi(image):
    """Calculate NDVI from Sentinel-2"""
    nir = image.select('B8')
    red = image.select('B4')
    ndvi = nir.subtract(red).divide(nir.add(red)).rename('NDVI')
    return image.addBands(ndvi)

# Apply to collection
s2_with_ndvi = s2_collection.map(calculate_ndvi)

# Get median NDVI
median_image = s2_with_ndvi.median()
ndvi_value = median_image.reduceRegion(
    ee.Reducer.mean(), 
    geometry, 
    30  # 30 meter scale
).getInfo()

print(f"Mean NDVI: {ndvi_value['NDVI']}")
```

### EVI (Enhanced Vegetation Index)

```python
def calculate_evi(image):
    """Calculate EVI from Sentinel-2"""
    nir = image.select('B8').multiply(0.0001)
    red = image.select('B4').multiply(0.0001)
    blue = image.select('B2').multiply(0.0001)
    
    evi = (nir.subtract(red)
           .divide(nir.add(red.multiply(6)).subtract(blue.multiply(7.5)).add(1))
           .multiply(2.5)
           .rename('EVI'))
    return image.addBands(evi)

# Usage
s2_with_evi = s2_collection.map(calculate_evi)
evi_value = s2_with_evi.median().reduceRegion(
    ee.Reducer.mean(), geometry, 30
).getInfo()

print(f"Mean EVI: {evi_value['EVI']}")
```

### NDMI (Normalized Difference Moisture Index)

```python
def calculate_ndmi(image):
    """Calculate NDMI (plant water moisture)"""
    nir = image.select('B8')
    swir = image.select('B11')
    ndmi = nir.subtract(swir).divide(nir.add(swir)).rename('NDMI')
    return image.addBands(ndmi)

# Usage
s2_with_ndmi = s2_collection.map(calculate_ndmi)
ndmi_value = s2_with_ndmi.median().reduceRegion(
    ee.Reducer.mean(), geometry, 30
).getInfo()

print(f"Mean NDMI (Plant Water): {ndmi_value['NDMI']}")
```

### SAVI (Soil-Adjusted Vegetation Index)

```python
def calculate_savi(image):
    """Calculate SAVI (soil moisture proxy)"""
    nir = image.select('B8')
    red = image.select('B4')
    savi = (nir.subtract(red)
            .divide(nir.add(red).add(0.5))
            .multiply(1.5)
            .rename('SAVI'))
    return image.addBands(savi)

# Usage
s2_with_savi = s2_collection.map(calculate_savi)
savi_value = s2_with_savi.median().reduceRegion(
    ee.Reducer.mean(), geometry, 30
).getInfo()

print(f"Mean SAVI (Soil Moisture): {savi_value['SAVI']}")
```

## Temperature Data (MODIS)

### Getting Land Surface Temperature

```python
# Get MODIS LST data
modis_collection = (ee.ImageCollection('MODIS/061/MOD11A2')
                    .filterBounds(geometry)
                    .filterDate('2024-01-01', '2024-03-31')
                    .select('LST_Day_1km'))

# Get median temperature
temp_median = modis_collection.median()

# Extract temperature value
temp_data = temp_median.reduceRegion(
    ee.Reducer.mean(),
    geometry,
    1000  # 1km scale
).getInfo()

# MODIS temperature is Kelvin * 0.02
temp_kelvin = temp_data['LST_Day_1km'] * 0.02
temp_celsius = temp_kelvin - 273.15

print(f"Mean Temperature: {temp_celsius:.1f}°C")
```

## Precipitation Data (CHIRPS)

### Getting Rainfall Data

```python
# Get CHIRPS rainfall
chirps_collection = (ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD')
                     .filterBounds(geometry)
                     .filterDate('2024-01-01', '2024-03-31')
                     .select('precipitation'))

# Get total rainfall (sum over period)
rainfall_total = chirps_collection.sum()

# Extract rainfall value
rainfall_data = rainfall_total.reduceRegion(
    ee.Reducer.mean(),
    geometry,
    5000  # 5km scale
).getInfo()

rainfall_mm = rainfall_data['precipitation']
print(f"Total Rainfall: {rainfall_mm:.1f} mm")
```

## Complete Analysis Example

```python
import ee

ee.Initialize()

# Study area
coordinates = [[-73.9, 40.7], [-73.8, 40.7], [-73.8, 40.8], [-73.9, 40.8]]
geometry = ee.Geometry.Polygon(coordinates)
date_range = ('2024-01-01', '2024-03-31')

# Get Sentinel-2
s2 = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
      .filterBounds(geometry)
      .filterDate(*date_range)
      .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)))

# Calculate indices
s2 = (s2.map(lambda img: img.addBands(
    img.select('B8').subtract(img.select('B4'))
    .divide(img.select('B8').add(img.select('B4')))
    .rename('NDVI')))
    .map(lambda img: img.addBands(
    img.select('B8').subtract(img.select('B11'))
    .divide(img.select('B8').add(img.select('B11')))
    .rename('NDMI'))))

# Get median
median = s2.median()

# Extract values
values = median.reduceRegion(ee.Reducer.mean(), geometry, 30).getInfo()

print(f"NDVI: {values['NDVI']:.3f}")
print(f"NDMI: {values['NDMI']:.3f}")

# Temperature
modis = (ee.ImageCollection('MODIS/061/MOD11A2')
         .filterBounds(geometry)
         .filterDate(*date_range)
         .select('LST_Day_1km'))
temp = modis.median().reduceRegion(ee.Reducer.mean(), geometry, 1000).getInfo()
temp_c = (temp['LST_Day_1km'] * 0.02) - 273.15
print(f"Temperature: {temp_c:.1f}°C")

# Rainfall
chirps = (ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD')
          .filterBounds(geometry)
          .filterDate(*date_range)
          .select('precipitation'))
rainfall = chirps.sum().reduceRegion(ee.Reducer.mean(), geometry, 5000).getInfo()
print(f"Rainfall: {rainfall['precipitation']:.1f} mm")
```

## Error Handling

```python
import ee

def safe_gee_analysis(geometry, start_date, end_date):
    """Perform GEE analysis with error handling"""
    try:
        ee.Initialize()
    except Exception as e:
        print(f"GEE initialization failed: {e}")
        return None
    
    try:
        # Query data
        collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
        filtered = collection.filterBounds(geometry).filterDate(start_date, end_date)
        count = filtered.size().getInfo()
        
        if count == 0:
            print("No images found for the specified parameters")
            return None
        
        # Calculate indices
        median = filtered.median()
        ndvi = median.select('B8').subtract(median.select('B4')).divide(
            median.select('B8').add(median.select('B4')))
        
        # Extract value
        value = ndvi.reduceRegion(ee.Reducer.mean(), geometry, 30).getInfo()
        return value.get('B8')
    
    except ee.EEException as e:
        print(f"EE API error: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None
```

## Useful GEE Resources

- **Official Docs**: https://developers.google.com/earth-engine
- **API Reference**: https://developers.google.com/earth-engine/apidocs
- **Code Editor**: https://code.earthengine.google.com/
- **Dataset Catalog**: https://developers.google.com/earth-engine/datasets
- **Community Forum**: https://groups.google.com/g/google-earth-engine-developers

## Key Datasets Used in EcoVision AI

| Dataset | Collection ID | Resolution | Update | Bands |
|---------|--------------|-----------|--------|-------|
| **Sentinel-2** | COPERNICUS/S2_SR_HARMONIZED | 10-20m | 5 days | B2-B12 |
| **MODIS LST** | MODIS/061/MOD11A2 | 1km | Daily | LST_Day_1km |
| **CHIRPS** | UCSB-CHG/CHIRPS/PENTAD | 5km | Daily/Pentad | precipitation |

---

For more information, see ANALYSIS_GUIDE.md for metric explanations.
