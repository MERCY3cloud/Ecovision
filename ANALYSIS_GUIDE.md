# EcoVision AI - Comprehensive Analysis Guide

## Overview

EcoVision AI implements a sophisticated satellite-based environmental analysis system powered by **Google Earth Engine (GEE)**. The system processes multi-spectral satellite imagery to calculate critical environmental metrics for forest monitoring and crop analysis.

## Satellite Data Sources

### 1. **Sentinel-2** (Optical Imagery)
- **Resolution**: 10-20 meters
- **Bands Used**: 
  - B2 (Blue) - 10m
  - B3 (Green) - 10m
  - B4 (Red) - 10m
  - B8 (Near Infrared/NIR) - 10m
  - B11 (Short-wave Infrared/SWIR) - 20m
- **Cloud Filter**: Maximum 20% cloud cover
- **Dataset**: COPERNICUS/S2_SR_HARMONIZED

### 2. **MODIS** (Land Surface Temperature)
- **Resolution**: 1 km
- **Product**: MOD11A2 (Daily LST)
- **Band**: LST_Day_1km
- **Unit**: Kelvin × 0.02 (converted to Celsius)
- **Dataset**: MODIS/061/MOD11A2

### 3. **CHIRPS** (Precipitation)
- **Resolution**: 5 km (global)
- **Product**: Pentad rainfall
- **Band**: precipitation
- **Unit**: Millimeters
- **Dataset**: UCSB-CHG/CHIRPS/PENTAD

## Analysis Metrics

### Vegetation Indices

#### 1. **NDVI** (Normalized Difference Vegetation Index)
```
Formula: NDVI = (NIR - RED) / (NIR + RED)
Range: -1.0 to 1.0
Interpretation:
  - < 0.0: Water/Barren land
  - 0.0-0.3: Sparse vegetation
  - 0.3-0.6: Moderate vegetation
  - 0.6-1.0: Dense vegetation (Healthy forest)
```

#### 2. **EVI** (Enhanced Vegetation Index)
```
Formula: EVI = 2.5 × (NIR - RED) / (NIR + 6×RED - 7.5×BLUE + 1)
Range: -1.0 to 1.0
Advantages:
  - Less sensitive to soil background
  - Better separation of dense vegetation
  - More responsive to canopy changes
```

#### 3. **Chlorophyll Index**
```
Formula: CI = (NIR / GREEN) - 1
Range: 0.0 to high values
Interpretation:
  - Higher values = More chlorophyll = Healthier plants
  - Direct indicator of plant health
```

#### 4. **NDMI** (Normalized Difference Moisture Index)
```
Also known as: Plant Water Moisture Index
Formula: NDMI = (NIR - SWIR) / (NIR + SWIR)
Range: -1.0 to 1.0
Interpretation:
  - High NDMI = Well-watered vegetation
  - Low NDMI = Water-stressed vegetation
  - Critical for detecting drought conditions
```

#### 5. **SAVI** (Soil-Adjusted Vegetation Index)
```
Also used as: Soil Moisture Index
Formula: SAVI = ((NIR - RED) / (NIR + RED + 0.5)) × 1.5
Range: -1.0 to 1.0
Advantages:
  - Adjusted for soil background
  - Better for sparse vegetation
  - Proxy for soil moisture content
```

### Environmental Metrics

#### 6. **Crop Greenness**
```
Formula: Crop_Greenness = (EVI × 0.6) + (NDVI × 0.4)
Range: 0.0 to 1.0
Interpretation:
  - Combined metric for crop vigor
  - Balanced weight between different vegetation indices
  - Direct indicator of crop productivity
```

#### 7. **Ground Temperature (LST)**
```
Source: MODIS Land Surface Temperature
Unit: Celsius (°C)
Interpretation:
  - Indicates surface heating/cooling
  - Useful for identifying water stress
  - Helps assess environmental conditions
  - Range: Typically -40°C to +80°C
```

#### 8. **Rainfall**
```
Source: CHIRPS Precipitation Database
Unit: Millimeters (mm)
Period: Cumulative over analysis date range
Interpretation:
  - Critical for water availability
  - Combined with other indices for drought assessment
  - Historical baseline for climate analysis
```

### Composite Health Metrics

#### 9. **Health Score**
```
Formula: Health_Score = (NDVI × 0.4) + (EVI × 0.3) + (NDMI × 0.2) + (Chlorophyll × 0.1)
Range: 0.0 to 1.0
Interpretation:
  - 0.8-1.0: Excellent health
  - 0.6-0.8: Good health
  - 0.4-0.6: Fair condition
  - 0.0-0.4: Poor/Stressed
```

#### 10. **Tree Survival Rate**
```
Formula: Survival_Rate = min(NDVI × 1.5, 1.0)
Range: 0.0 to 1.0 (0-100%)
Interpretation:
  - Estimated percentage of tree survival
  - Based on vegetation vigor
  - Higher vegetation = Better survival prospects
```

## Data Processing Pipeline

### Step 1: Geometry Setup
```
- User uploads shapefile or specifies project bounds
- System creates GEE geometry from coordinates
- Fallback: Global bounds if no geometry specified
```

### Step 2: Image Collection
```
- Query Sentinel-2 for date range
- Filter by cloud cover (< 20%)
- Filter by geographic bounds
- Collect multiple images per location
```

### Step 3: Index Calculation
```
- Calculate each vegetation index independently
- Create median composite for stability
- Reduce noise from single images
```

### Step 4: Spatial Aggregation
```
- Extract mean values over study area
- Use ee.Reducer.mean() for each index
- Return single value per metric per period
```

### Step 5: Derived Metrics
```
- Calculate crop greenness from base indices
- Compute health score from weighted combination
- Estimate survival rate from NDVI
```

### Step 6: Database Storage
```
- Create Analysis record in database
- Store all metrics with metadata
- Link to project for history tracking
```

## Code Implementation

### Backend Analysis Function
Location: `api/views/analysis.py` → `calculate_comprehensive_analysis()`

```python
def calculate_comprehensive_analysis(project, start_date, end_date):
    """
    Main analysis function that orchestrates GEE processing
    Returns dict with all calculated metrics
    """
    # 1. Prepare geometry from project bounds
    # 2. Query Sentinel-2 imagery
    # 3. Calculate all vegetation indices
    # 4. Get temperature data (MODIS)
    # 5. Get rainfall data (CHIRPS)
    # 6. Derive composite metrics
    # 7. Return results dictionary
```

### GEE Utilities
Location: `api/gee_utils.py`

**Available Classes/Methods:**
- `GEEClient.initialize()` - Initialize GEE authentication
- `GEEClient.get_sentinel_2_collection()` - Fetch Sentinel-2 images
- `GEEClient.get_modis_temperature()` - Fetch temperature data
- `GEEClient.get_chirps_rainfall()` - Fetch precipitation data
- `GEEClient.calculate_ndvi()` - NDVI calculation
- `GEEClient.calculate_evi()` - EVI calculation
- `GEEClient.calculate_chlorophyll_index()` - Chlorophyll index
- `GEEClient.calculate_ndmi()` - NDMI (moisture) calculation
- `GEEClient.calculate_savi()` - SAVI (soil-adjusted) calculation

### Frontend Display
Location: `templates/main/dashboard.html` → `displayAnalysisResults()`

**Displays:**
- Progress bars for each metric
- Color-coded health indicators
- Data source and timestamp
- Organized by metric category

## API Endpoint

### POST `/api/analysis/`

**Request:**
```json
{
  "project_id": "project_1234567890",
  "start_date": "2023-01-01",
  "end_date": "2023-12-31"
}
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Analysis completed successfully",
  "analysis_id": 42,
  "data": {
    "ndvi": 0.65,
    "evi": 0.52,
    "chlorophyll_index": 0.58,
    "plant_water_moisture": 0.42,
    "soil_moisture_index": 0.55,
    "crop_greenness": 0.71,
    "rainfall": 125.5,
    "ground_temperature": 24.3,
    "health_score": 0.68,
    "trees_survival_rate": 0.92,
    "data_source": "Google Earth Engine (Sentinel-2, MODIS, CHIRPS)",
    "analysis_date": "2024-01-29T20:15:30"
  }
}
```

## Error Handling

### Fallback Strategy
If GEE API call fails:
1. System logs the error
2. Returns pre-calculated reasonable values
3. Marks data as "fallback" in metadata
4. Allows analysis to complete gracefully

### Common Issues & Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| "No GEE credentials" | Missing authentication | Set GEE_CREDENTIALS_PATH environment variable |
| "Region has no data" | No Sentinel-2 coverage | Check satellite availability for region |
| "Too much cloud cover" | Cloudy period | Adjust date range to clearer period |
| Timeout | Large region/long period | Break into smaller date ranges |

## Performance Optimization

### Caching Strategy
- Results stored in Analysis model
- Retrieve historical data without re-computation
- Compare trends across multiple analyses

### Scale Limitations
- Sentinel-2: Best for areas < 1000 km²
- MODIS: Suitable for any size (1 km resolution)
- CHIRPS: Global coverage (5 km resolution)

### Computation Time
- Small region (< 100 km²): 5-10 seconds
- Medium region (100-1000 km²): 10-30 seconds
- Large region (> 1000 km²): 30-120 seconds

## Future Enhancements

1. **Time Series Analysis**
   - Track metrics over multiple years
   - Detect trends and anomalies
   - Seasonal pattern analysis

2. **Machine Learning Integration**
   - Predict future vegetation conditions
   - Classify land use types
   - Detect deforestation patterns

3. **Advanced Indices**
   - GNDVI (Green NDVI)
   - NDBI (Normalized Difference Built-up Index)
   - BAI (Burn Area Index)
   - Soil Moisture Index (SMI)

4. **Real-time Monitoring**
   - Automated daily/weekly updates
   - Alert system for anomalies
   - Mobile app notifications

5. **Integration with Climate Data**
   - CO2 levels
   - Air quality metrics
   - Wind patterns

## References

- Google Earth Engine API: https://developers.google.com/earth-engine
- Sentinel-2: https://sentinel.esa.int/web/sentinel/missions/sentinel-2
- MODIS LST: https://lpdaac.usgs.gov/products/mod11a2v006/
- CHIRPS: https://www.chc.ucsb.edu/data/chirps
- Vegetation Index Theory: https://en.wikipedia.org/wiki/Normalized_difference_vegetation_index

---

**Last Updated**: January 29, 2026
**Version**: 1.0
