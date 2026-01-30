# Getting Real Satellite Data - Complete Setup Guide

## Overview

Your EcoVision AI system is now configured to fetch **real satellite data** from Google Earth Engine (GEE). This guide will walk you through the setup process.

## What You Get With Real Data

✅ **Sentinel-2 Multispectral Imagery** (10-20m resolution)
- NDVI, EVI, Chlorophyll Index
- Global coverage, updated every 5 days
- Automatic cloud filtering (< 20% clouds)

✅ **MODIS Land Surface Temperature** (1km resolution)
- Ground/surface temperature
- Daily updates
- Global coverage

✅ **CHIRPS Precipitation Data** (5km resolution)
- Rainfall measurements
- Daily precipitation totals
- Global coverage

✅ **Real-time Analysis**
- Date-specific results (not simulated)
- Actual satellite measurements
- Historical trend tracking

## Quick Start (5 minutes)

### Step 1: Authenticate Google Earth Engine

Open PowerShell and run:

```powershell
# Navigate to project directory
cd C:\Users\ADMIN\Desktop\EcoVision_AI

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Authenticate with Google Earth Engine
python -m earthengine authenticate
```

**What happens:**
1. Browser window opens automatically
2. Sign in with your Google account (create one if needed)
3. Click "Allow" to give permission
4. You'll see a message confirming success

### Step 2: Verify Setup

Still in PowerShell, run:

```powershell
python test_gee.py
```

Expected output:
```
✓ earthengine-api is installed
✓ Google Earth Engine initialized successfully!
✓ Successfully queried Sentinel-2 imagery!
✓ Successfully accessed MODIS temperature data!
✓ Successfully accessed CHIRPS rainfall data!
✓ All tests passed! GEE is ready to use.
```

If you see errors, check the Troubleshooting section below.

### Step 3: Start the Server

```powershell
python manage.py runserver
```

Server should start normally. You're now ready to fetch real data!

## Using Real Data in the App

1. **Create a Project** (optional: upload shapefile for better accuracy)
2. **Go to Analysis Tab**
3. **Select:**
   - Project
   - Start Date (e.g., 2024-01-01)
   - End Date (e.g., 2024-03-31)
4. **Click "Run Analysis"**
5. **Watch the console** for real GEE queries executing
6. **See results** with real satellite data!

## Understanding the Console Output

When you run an analysis, you'll see logs like:

```
Starting comprehensive analysis for project project_1234567890
Date range: 2024-01-01 to 2024-03-31
GEE initialized successfully
Querying Sentinel-2 imagery...
Found 45 Sentinel-2 images          ← Real data fetched!
Calculating vegetation indices...
Extracting vegetation indices from imagery
NDVI: 0.6523                         ← Real calculated value
EVI: 0.5287
Chlorophyll Index: 0.5847
Plant Water Moisture (NDMI): 0.4251
Soil Moisture Index (SAVI): 0.4892
Calculated crop greenness: 0.7055
Fetching MODIS temperature data...
Found 89 MODIS temperature images   ← Real temperature data
Ground temperature: 24.3°C
Fetching CHIRPS rainfall data...
Found 15 CHIRPS rainfall records    ← Real rainfall data
Total rainfall: 125.5mm
Health score: 0.6823
Tree survival rate: 0.9776
Analysis completed successfully using real GEE data
```

## Frontend Indicators

The analysis results page will show:

- **Green banner**: "Real Data Analysis Complete!" = Using real satellite data
- **Yellow banner**: "Using Fallback Data" = GEE authentication not working

## Troubleshooting

### Problem 1: "No module named 'ee'"
```
ImportError: No module named 'ee'
```

**Solution:**
```powershell
pip install earthengine-api
```

### Problem 2: "EE is not initialized"
```
ee.EEException: EE is not initialized
```

**Solution:**
```powershell
python -m earthengine authenticate
```
Then restart the server.

### Problem 3: Browser doesn't open during authentication
```powershell
# Run authentication manually
python -m earthengine authenticate --auth_mode=localhost
```

### Problem 4: "Quota exceeded"
```
ee.EEException: quota exceeded
```

**Cause:** GEE has rate limits
**Solution:** Wait a few minutes, then try again

### Problem 5: "No data found for region"
```
Warning: No Sentinel-2 images found for the specified date range
```

**Causes:**
- Region has no satellite coverage
- Date range too old (Sentinel-2 started full coverage in 2017)
- Too much cloud cover

**Solutions:**
- Try a different date range
- Try a different location
- Check if location is in a remote area without coverage

### Problem 6: Timeout on large regions
```
TimeoutError or long processing (> 2 minutes)
```

**Cause:** Processing large areas takes time
**Solution:**
- Reduce geographic area (< 1000 km²)
- Shorten date range (< 3 months)
- Or be patient - some queries take 1-2 minutes

## Best Practices

### For Fastest Results
- ✅ Small study area (< 100 km²)
- ✅ Short date range (1-3 months)
- ✅ Recent dates (2020 onward)
- ✅ Summer months (less cloud cover)

### For Most Accurate Results
- ✅ Define project bounds with shapefile
- ✅ Use recent dates (2021+)
- ✅ Allow 15-30 seconds for processing
- ✅ Check cloud-free dates for your region

### Avoid
- ❌ Very large regions (> 2000 km²) - will timeout
- ❌ Very old dates (< 2015) - limited data
- ❌ Rainy seasons for your location - high cloud cover
- ❌ Running multiple analyses simultaneously

## Comparison: Mock vs Real Data

### Mock Data (Fallback)
- Same values every time
- Useful for testing UI
- No real satellite information
- Instant results

### Real Data (After Authentication)
- Different values based on actual satellite observations
- Location and date-specific
- Shows real environmental conditions
- Slower (5-30 seconds typical)

## Advanced: Service Account Setup

For production deployments, you can use Google Cloud service accounts:

1. Go to https://console.cloud.google.com/
2. Create a new project
3. Enable Earth Engine API
4. Create a service account
5. Download JSON key file
6. Set environment variable:
   ```powershell
   $env:GEE_CREDENTIALS_PATH = "C:\path\to\service-account-key.json"
   ```

The code will automatically use this if available.

## Performance Tips

| Setup | Speed | Accuracy |
|-------|-------|----------|
| 50 km², 1 month, 2024 | 5-10s | Excellent |
| 500 km², 3 months, 2024 | 15-30s | Excellent |
| 1000 km², 6 months, 2024 | 30-60s | Good |
| 5000 km², 1 year, 2024 | 60-120s | Fair |

## What to Do Next

1. ✅ Complete authentication (`python -m earthengine authenticate`)
2. ✅ Run test script (`python test_gee.py`)
3. ✅ Start server (`python manage.py runserver`)
4. ✅ Create projects and run analysis
5. ✅ Monitor console logs to see real GEE queries
6. ✅ Analyze real satellite data!

## Getting Help

1. **Check server logs** (console where `manage.py runserver` runs)
2. **Read ANALYSIS_GUIDE.md** for metric explanations
3. **Review GEE_SETUP.md** for detailed API information
4. **Check GEE documentation**: https://developers.google.com/earth-engine

## Success Indicators

You'll know it's working when:

1. ✅ `test_gee.py` shows all tests passed
2. ✅ Server starts without GEE errors
3. ✅ Analysis shows "Real Data Analysis Complete!"
4. ✅ Metrics change based on date range and location
5. ✅ Console shows "Sentinel-2 images found: X"
6. ✅ Results complete in 5-30 seconds

---

**Questions?** Check the markdown files in the project root:
- `GEE_SETUP.md` - Detailed GEE documentation
- `ANALYSIS_GUIDE.md` - Satellite metrics explained
- `README.md` - Project overview

**Ready to see real satellite data?** Run `test_gee.py` now!
