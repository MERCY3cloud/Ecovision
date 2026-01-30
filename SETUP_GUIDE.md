# EcoVision AI - Satellite Forest Monitoring System

A fully functional Django-based web application for comprehensive forest and agricultural monitoring using satellite data from Google Earth Engine.

## Features

### 🛰️ Satellite Data Analysis
- **NDVI (Normalized Difference Vegetation Index)**: Measures vegetation health
- **EVI (Enhanced Vegetation Index)**: Improved vegetation detection
- **SAVI (Soil-Adjusted Vegetation Index)**: Soil moisture assessment
- **NDMI (Normalized Difference Moisture Index)**: Plant water moisture
- **Chlorophyll Index**: Leaf chlorophyll content
- **Crop Greenness**: Combined greenness metrics
- **Rainfall Analysis**: CHIRPS precipitation data
- **Ground Temperature**: MODIS LST data
- **Soil Moisture**: Sentinel-1 moisture estimation

### 🌳 Afforestation Detection
- Compare vegetation indices across multiple time periods
- Detect significant forest growth
- Calculate percentage of afforested areas
- NDVI change tracking

### 🗺️ Shapefile Management
- Upload existing shapefiles
- Auto-generate shapefiles from:
  - Bounding box coordinates
  - Center point + radius
  - Polygon vertices
- Pre-built shapefile library
- Area calculation in hectares

### 📊 Data Visualization
- Interactive charts with Chart.js
- Time-series analysis
- Multi-metric comparison
- Real-time dashboard
- Interactive maps with Leaflet

### 👥 User Management
- Secure authentication
- Project-based organization
- User-owned projects and analyses

## Tech Stack

- **Backend**: Django 5.2, Django REST Framework
- **Satellite API**: Google Earth Engine
- **Mapping**: Leaflet.js, OpenStreetMap
- **Visualization**: Chart.js
- **Geospatial**: Shapely, GeoPandas, Rasterio
- **Frontend**: Tailwind CSS, HTML5, JavaScript

## Installation

### Prerequisites
- Python 3.10+
- PostgreSQL with PostGIS (for spatial data)
- Virtual Environment

### Setup Steps

1. **Clone and Create Virtual Environment**
```bash
cd c:\Users\ADMIN\Desktop\EcoVision_AI
python -m venv venv
venv\Scripts\activate
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Setup Environment Variables**
Create `.env` file:
```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_ENGINE=django.contrib.gis.db.backends.postgis
DB_NAME=ecovision_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432
GEE_CREDENTIALS_PATH=/path/to/gee-credentials.json
```

4. **Setup Google Earth Engine**
```bash
# Authenticate with GEE
earthengine authenticate

# Or provide service account credentials
# Set GEE_CREDENTIALS_PATH in .env
```

5. **Database Setup**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create Admin User**
```bash
python manage.py createsuperuser
```

7. **Run Development Server**
```bash
python manage.py runserver
```

Access at: `http://localhost:8000`

## API Endpoints

### Projects
- `GET /api/projects/` - List all projects
- `POST /api/projects/` - Create project
- `DELETE /api/projects/{id}/` - Delete project

### Analysis
- `POST /api/projects/{id}/analysis/run/` - Run comprehensive analysis
- `GET /api/projects/{id}/analyses/` - Get project analyses
- `GET /api/projects/{id}/analysis/{analysis_id}/` - Get analysis detail
- `GET /api/projects/{id}/graph-data/` - Get data for visualization

### Afforestation Detection
- `POST /api/projects/{id}/afforestation/detect/` - Detect afforestation
- `GET /api/projects/{id}/afforestation/detections/` - Get detections

### Shapefiles
- `POST /api/projects/{id}/shapefile/upload/` - Upload shapefile
- `POST /api/projects/{id}/shapefile/create-area/` - Create from area
- `POST /api/projects/{id}/shapefile/create-bounds/` - Create from bounds
- `GET /api/shapefiles/available/` - List available shapefiles

## Usage Examples

### Create a Project
```javascript
const response = await fetch('/api/projects/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({
        name: 'Amazon Monitoring',
        location: 'Amazon Rainforest'
    })
});
```

### Run Analysis
```javascript
const response = await fetch('/api/projects/project_123/analysis/run/', {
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
console.log('NDVI:', result.analysis.metrics.ndvi);
console.log('Crop Greenness:', result.analysis.metrics.crop_greenness);
console.log('Rainfall:', result.analysis.metrics.rainfall);
```

### Detect Afforestation
```javascript
const response = await fetch('/api/projects/project_123/afforestation/detect/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({
        period_1_start: '2020-01-01',
        period_1_end: '2020-12-31',
        period_2_start: '2023-01-01',
        period_2_end: '2023-12-31'
    })
});
const result = await response.json();
console.log('Afforestation Detected:', result.detection.afforestation_detected);
console.log('NDVI Change:', result.detection.ndvi_change);
console.log('% Afforested:', result.detection.percentage_afforested);
```

### Create Shapefile from Area
```javascript
const response = await fetch('/api/projects/project_123/shapefile/create-area/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
    },
    body: JSON.stringify({
        latitude: -15.5,
        longitude: -56.0,
        radius_km: 50
    })
});
```

### Get Visualization Data
```javascript
const response = await fetch('/api/projects/project_123/graph-data/?metric=ndvi', {
    headers: { 'Authorization': `Bearer ${token}` }
});
const data = await response.json();
// data.labels - dates
// data.datasets.ndvi - NDVI values over time
```

## Dashboard Features

### Sections
1. **Dashboard**: Overview with stats and map
2. **Projects**: Manage all projects
3. **Analysis**: Run satellite analysis
4. **Afforestation**: Detect forest growth
5. **Shapefiles**: Manage geographic boundaries
6. **Visualization**: View data charts

### Metrics Displayed
- **NDVI**: -1 to 1 (higher = healthier vegetation)
- **EVI**: -1 to 1 (improved NDVI)
- **Crop Greenness**: 0-1 scale
- **Chlorophyll Index**: 0-1 scale
- **Plant Water Moisture**: -1 to 1
- **Soil Moisture Index**: -1 to 1
- **Rainfall**: mm/period
- **Temperature**: Celsius
- **Health Score**: 0-100%

## File Structure

```
EcoVision_AI/
├── api/
│   ├── views/
│   │   ├── analysis.py          # Analysis endpoints
│   │   ├── projects.py          # Project endpoints
│   │   ├── satellite.py         # Legacy satellite
│   │   └── ...
│   ├── gee_utils.py             # Google Earth Engine utilities
│   ├── shapefile_utils.py       # Shapefile management
│   ├── models.py                # Database models
│   ├── serializers.py           # API serializers
│   ├── urls.py                  # URL routing
│   └── ...
├── config/
│   ├── settings.py              # Django settings
│   ├── urls.py                  # Main URL config
│   └── ...
├── templates/
│   └── main/
│       └── dashboard.html       # Main dashboard UI
├── media/
│   └── shapefiles/              # Uploaded shapefiles
├── static_files/                # Static assets
└── manage.py
```

## Google Earth Engine Integration

### Supported Datasets
- **Sentinel-2**: Multispectral imagery (10-60m resolution)
- **MODIS**: Land surface temperature
- **CHIRPS**: Precipitation data
- **Sentinel-1**: SAR moisture data

### Authentication
1. Install earthengine-api: `pip install earthengine-api`
2. Authenticate: `earthengine authenticate`
3. Or use service account JSON in `GEE_CREDENTIALS_PATH`

### Data Processing Flow
1. User selects project with shapefile
2. System fetches satellite imagery for date range
3. Calculates requested indices
4. Aggregates statistics over project area
5. Stores results in database
6. Visualizes on dashboard

## Advanced Features

### Batch Analysis
Run analysis on multiple projects simultaneously

### Time-Series Comparison
Compare metrics across months/years

### Automated Alerts
Monitor for significant changes in vegetation

### Export Data
Download results as CSV/GeoJSON

### Custom Indices
Add your own vegetation indices

## Performance Tips

1. **Optimize Date Ranges**: Shorter ranges process faster
2. **Reduce Project Area**: Smaller areas load quicker
3. **Cache Results**: Use stored analyses
4. **Batch Requests**: Process multiple analyses together

## Troubleshooting

### GEE Authentication Failed
- Verify earthengine-api is installed
- Check GEE_CREDENTIALS_PATH environment variable
- Run: `earthengine authenticate`

### Database Connection Error
- Ensure PostgreSQL with PostGIS is running
- Check DB credentials in .env
- Run migrations: `python manage.py migrate`

### No Satellite Data Available
- Check date range has imagery available
- Verify project area is valid
- Reduce cloud cover threshold

### Shapefile Upload Failed
- Ensure .shp, .shx, .dbf files present
- Check coordinate system (EPSG:4326 preferred)
- Verify file permissions

## Contributing

1. Create feature branch
2. Make changes
3. Run tests
4. Submit pull request

## License

MIT License

## Support

For issues and questions, contact the development team.

## Roadmap

- [ ] Machine learning classification
- [ ] Real-time monitoring alerts
- [ ] Mobile app
- [ ] Advanced time-series forecasting
- [ ] Integration with other satellite APIs
- [ ] Multi-language support
- [ ] Community shapefile library
