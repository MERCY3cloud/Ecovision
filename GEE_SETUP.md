# Google Earth Engine Setup Guide

## Prerequisites

1. **Google Account** - You need a Google account to access GEE
2. **Python 3.7+** - Already installed
3. **earthengine-api** - Already installed (`pip install earthengine-api`)

## Step 1: Sign Up for Google Earth Engine

1. Go to https://signup.earthengine.google.com/
2. Sign in with your Google account
3. Wait for approval (usually instant)
4. Go to https://code.earthengine.google.com/ to verify access

## Step 2: Authenticate Locally

Run this command to authenticate your machine:

```bash
python -m earthengine authenticate
```

**Windows Users:**
```powershell
.venv\Scripts\python -m earthengine authenticate
```

This will:
1. Open a browser window
2. Ask for permission to access Google Earth Engine
3. Generate a token that's saved locally

## Step 3: Verify Installation

Run this test script:

```bash
python -c "import ee; ee.Initialize(); print('GEE is ready!')"
```

If successful, you'll see: `GEE is ready!`

## Step 4: Enable Environment Setup (Optional)

For production/server environments, you can use service accounts:

1. Create a service account at https://console.cloud.google.com/
2. Download the JSON key file
3. Set environment variable:
   ```bash
   export GEE_CREDENTIALS_PATH=/path/to/service-account-key.json
   ```

## Step 5: Using the System

Once authenticated:

1. Start the Django server:
   ```bash
   python manage.py runserver
   ```

2. Create a project (with optional shapefile bounds)

3. Go to Analysis tab

4. Select project, start date, and end date

5. Click "Run Analysis"

6. System will:
   - Query real Sentinel-2 satellite imagery
   - Calculate indices from actual satellite data
   - Fetch temperature from MODIS
   - Retrieve rainfall from CHIRPS
   - Display real results

## Data Available

### Sentinel-2 Imagery
- **Coverage**: Global, updated every 5 days
- **Resolution**: 10-20 meters
- **Bands**: All multispectral bands available
- **Cloud Filter**: Automatic (< 20% cloud cover)

### MODIS Temperature
- **Coverage**: Global
- **Resolution**: 1 km
- **Update**: Daily
- **Data**: Land Surface Temperature

### CHIRPS Rainfall
- **Coverage**: Global
- **Resolution**: 5 km
- **Data**: Daily or pentad (5-day) precipitation

## Troubleshooting

### Error: "No module named 'ee'"
```bash
pip install earthengine-api
```

### Error: "EE is not initialized"
```bash
python -m earthengine authenticate
```

### Error: "Region has no data"
- The satellite may not have coverage for that area on those dates
- Try adjusting the date range to a more recent period
- Try a different geographic location

### Error: "Quota exceeded"
- GEE has rate limits
- Wait a few minutes before trying again
- Break analysis into smaller date ranges

### Timeout on large regions
- Sentinel-2 works best for < 1000 km² regions
- For larger areas, use MODIS data instead
- Try shorter date ranges

## Key Differences: Real vs Mock Data

### With Real Data (Authenticated)
✓ Actual satellite measurements
✓ Date-specific analysis
✓ Real weather impact detection
✓ Historical trend analysis
✓ Location-specific accuracy

### With Mock Data (Fallback)
✗ Simulated reasonable values
✗ Same values regardless of date
✗ Cannot detect real changes
✗ For demo/testing only

## Performance Tips

1. **Smaller regions = Faster**
   - Process < 100 km² for best speed

2. **Shorter date ranges = Faster**
   - 3-month ranges: 5-10 seconds
   - 1-year ranges: 15-30 seconds
   - Multi-year: 30-120 seconds

3. **Recent dates = Better**
   - Sentinel-2 coverage increased after 2018
   - Most complete data: 2019-present

4. **Cloud-free periods**
   - Summer months generally better
   - Avoid rainy seasons for your region

## Next Steps

1. Authenticate GEE on your machine
2. Restart Django server
3. Test with a small region and recent date range
4. Watch the server logs for GEE queries executing
5. Analyze the real data displayed!

---

Need help? Check the [ANALYSIS_GUIDE.md](./ANALYSIS_GUIDE.md) for metric explanations.
