# EcoVision AI - Quick Start Guide

## 5-Minute Setup

### 1. Install Dependencies
```bash
cd c:\Users\ADMIN\Desktop\EcoVision_AI
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Setup
Create `.env` file in project root:
```
SECRET_KEY=django-insecure-test-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=django.contrib.gis.db.backends.postgis
DB_NAME=ecovision
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432
CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000
```

### 3. Database
```bash
# Ensure PostgreSQL + PostGIS is running
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. Run Server
```bash
python manage.py runserver
```

Visit: `http://localhost:8000/`

## Dashboard Usage

### Create Your First Project
1. Click **+ New Project**
2. Enter project name (e.g., "Forest Alpha")
3. Enter location (e.g., "Brazil")
4. Click Create

### Add Shapefile (Area to Monitor)
Choose ONE method:

**Method A: Upload Existing Shapefile**
1. Click **📤 Upload Shapefile**
2. Select project
3. Choose .shp file
4. Upload

**Method B: Create from Center Point + Radius**
1. Go to **Shapefiles** tab
2. Click **🔵 Create from Area**
3. Enter latitude, longitude, radius (km)
4. Create

**Method C: Create from Bounding Box**
1. Go to **Shapefiles** tab
2. Click **📦 Create from Bounds**
3. Enter coordinates as: `[[lon1,lat1], [lon2,lat2], ...]`
4. Create

### Run Analysis
1. Go to **Analysis** tab
2. Select project
3. Choose date range (start & end date)
4. Click **Run Analysis**
5. Wait for results

**You'll get these metrics:**
- NDVI (vegetation health)
- EVI (enhanced vegetation)
- Crop Greenness (0-1)
- Chlorophyll Index (0-1)
- Plant Water Moisture (-1 to 1)
- Soil Moisture Index (-1 to 1)
- Rainfall (mm)
- Ground Temperature (°C)
- Health Score (0-100%)

### Detect Afforestation
1. Go to **Afforestation** tab
2. Select project
3. Set two time periods:
   - **Period 1**: Baseline (e.g., 2020-01-01 to 2020-12-31)
   - **Period 2**: Comparison (e.g., 2023-01-01 to 2023-12-31)
4. Click **Detect**

**Results show:**
- ✅ Afforestation detected or ❌ Not detected
- NDVI change value
- Percentage of area afforested

### View Charts & Graphs
1. Go to **Visualization** tab
2. Select project
3. Choose metric (NDVI, EVI, Rainfall, etc.)
4. Click **Load**
5. View time-series chart

### View Dashboard Stats
- **Total Projects**: Number of projects
- **Total Area**: Combined hectares
- **Avg Health**: Average health score
- **Quick Stats**: Latest metrics
- **Project Map**: Location visualization
- **NDVI Trend**: Chart over time

## API Quick Examples

### Authentication Token
```javascript
// After login, token is stored:
const token = localStorage.getItem('token');
// or
const token = sessionStorage.getItem('token');
```

### Fetch All Projects
```javascript
const response = await fetch('/api/projects/', {
    headers: { 'Authorization': `Bearer ${token}` }
});
const projects = await response.json();
console.log(projects);
```

### Run Analysis Programmatically
```javascript
const projectId = 'project_123';
const response = await fetch(`/api/projects/${projectId}/analysis/run/`, {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({
        start_date: '2023-01-01',
        end_date: '2023-12-31',
        analysis_type: 'comprehensive'
    })
});
const result = await response.json();
console.log('Health Score:', result.analysis.metrics.health_score);
```

### Get Graph Data
```javascript
const metric = 'ndvi'; // or: evi, rainfall, ground_temperature, etc.
const response = await fetch(`/api/projects/${projectId}/graph-data/?metric=${metric}`, {
    headers: { 'Authorization': `Bearer ${token}` }
});
const data = await response.json();
// data.labels = dates
// data.datasets[metric] = values
```

## Troubleshooting

### Issue: "No shapefile found"
**Solution**: Upload or create a shapefile first before running analysis

### Issue: "Insufficient satellite data"
**Solution**: Try a larger date range or area with less cloud cover

### Issue: "Database connection error"
**Solution**: 
```bash
# Ensure PostgreSQL is running
# Windows: Start PostgreSQL service
# Check .env credentials match your PostgreSQL setup
```

### Issue: Dashboard not loading
**Solution**:
```bash
# Clear browser cache
# Check token in localStorage/sessionStorage
# Verify you're logged in
```

### Issue: GEE authentication failed
**Solution**:
```bash
pip install earthengine-api
earthengine authenticate
# Or set GEE_CREDENTIALS_PATH in .env
```

## Next Steps

1. **Explore**: Browse the dashboard sections
2. **Create Projects**: Add multiple study areas
3. **Run Analyses**: Compare different time periods
4. **Track Growth**: Use afforestation detection
5. **Visualize**: View metrics in charts
6. **Export**: Download results (coming soon)

## Key Keyboard Shortcuts
- `Ctrl+Enter`: Submit forms
- `Esc`: Close modals

## Supported Browsers
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## System Requirements
- Python 3.10+
- PostgreSQL 12+ with PostGIS
- 2GB RAM minimum
- Internet connection (for satellite data)

## Data Sources
- **Sentinel-2**: EU Copernicus Program
- **MODIS**: NASA
- **CHIRPS**: UCSB/Google
- **Sentinel-1**: EU Copernicus Program

## Contact & Support
- Check SETUP_GUIDE.md for detailed docs
- Review API endpoints in api/urls.py
- Check models.py for data structure
- Review gee_utils.py for satellite functions

---

**Ready to monitor forests? Start with "Create Your First Project" above!** 🌳
