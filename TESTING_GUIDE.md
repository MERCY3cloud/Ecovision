# EcoVision AI - Testing Guide

## Pre-Test Checklist

- [ ] Python 3.10+ installed
- [ ] PostgreSQL with PostGIS running
- [ ] Virtual environment activated
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] .env file created with database credentials
- [ ] Migrations run: `python manage.py migrate`
- [ ] Superuser created: `python manage.py createsuperuser`
- [ ] Google Earth Engine authenticated: `earthengine authenticate`

## Quick Test (5 minutes)

### 1. Start Server
```bash
python manage.py runserver
```
Visit: http://localhost:8000/dashboard/

### 2. Create Test Project
1. Click "+ New Project"
2. Name: "Test Forest"
3. Location: "Test Area"
4. Create

### 3. Add Shapefile
1. Go to Shapefiles tab
2. Click "🔵 Create from Area"
3. Latitude: -15.5
4. Longitude: -56.0
5. Radius: 20 km
6. Create

Expected result: Card showing area in hectares

### 4. Run Analysis
1. Go to Analysis tab
2. Select "Test Forest"
3. Start date: 2023-01-01
4. End date: 2023-12-31
5. Click Run

Expected result: 
- Status: "Processing..."
- After 30-60 seconds: Metrics displayed
  - NDVI value (~0.1 to 0.8)
  - EVI value (~0.05 to 0.5)
  - All 9 metrics shown
  - Health Score (0-100%)

### 5. Detect Afforestation
1. Go to Afforestation tab
2. Select "Test Forest"
3. Period 1: 2020-01-01 to 2020-12-31
4. Period 2: 2023-01-01 to 2023-12-31
5. Click Detect

Expected result:
- "✅ DETECTED" or "❌ NOT DETECTED"
- NDVI Change value
- % Afforested

### 6. View Chart
1. Go to Visualization tab
2. Select "Test Forest"
3. Choose "NDVI"
4. Click Load

Expected result: Line chart with NDVI values over time

---

## Comprehensive Testing

### API Testing

#### Test 1: Authentication
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"your-password"}'
```

Expected: JSON with `token`

#### Test 2: List Projects
```bash
curl -X GET http://localhost:8000/api/projects/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Expected: JSON array of projects

#### Test 3: Create Project
```bash
curl -X POST http://localhost:8000/api/projects/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"name":"API Test","location":"Africa"}'
```

Expected: `{"success": true, "data": {...}}`

#### Test 4: Run Analysis
```bash
curl -X POST http://localhost:8000/api/projects/PROJECT_ID/analysis/run/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "start_date":"2023-06-01",
    "end_date":"2023-12-31",
    "analysis_type":"comprehensive"
  }'
```

Expected: Analysis results with all metrics

#### Test 5: Get Graph Data
```bash
curl -X GET http://localhost:8000/api/projects/PROJECT_ID/graph-data/?metric=ndvi \
  -H "Authorization: Bearer YOUR_TOKEN"
```

Expected: JSON with labels and datasets

---

## Feature Testing Checklist

### Dashboard (✓ = Working)
- [ ] Stats display (total projects, area, health)
- [ ] Map loads and shows markers
- [ ] Quick stats update
- [ ] Recent projects list appears
- [ ] NDVI chart renders

### Projects Section
- [ ] Grid displays all projects
- [ ] Create project modal works
- [ ] Project names and areas show
- [ ] Delete button functional
- [ ] Responsive on mobile

### Analysis Section
- [ ] Project dropdown populates
- [ ] Date pickers work
- [ ] Analysis runs without error
- [ ] All 9 metrics display
- [ ] Health score calculates
- [ ] Loading spinner shows

### Afforestation Section
- [ ] Project dropdown works
- [ ] Date range inputs functional
- [ ] Detection completes
- [ ] Results show (DETECTED/NOT DETECTED)
- [ ] NDVI change displays
- [ ] Percentage afforested shows

### Shapefiles Section
- [ ] Upload modal works
- [ ] Create from area modal functional
- [ ] Create from bounds modal works
- [ ] Shapefiles list appears
- [ ] Area calculations correct

### Visualization Section
- [ ] Project selector works
- [ ] Metric dropdown shows options
- [ ] Chart loads data
- [ ] Chart renders correctly
- [ ] Multiple metrics viewable

### Navigation
- [ ] Sidebar buttons switch sections
- [ ] Active button highlighting works
- [ ] All sections accessible
- [ ] Logout functional

---

## Performance Testing

### Test Data Volume

**Small Test (< 10 seconds)**
- Area: 100-500 sq km
- Date range: 1 month
- Location: One region

**Medium Test (10-60 seconds)**
- Area: 500-5000 sq km
- Date range: 3-6 months
- Location: One state

**Large Test (60+ seconds)**
- Area: 5000-50000 sq km
- Date range: 1 year
- Location: Multiple states

### Load Testing

Test with multiple concurrent users:
```bash
# Using Apache Bench (ab)
ab -n 100 -c 10 http://localhost:8000/api/projects/
```

Expected: Server handles requests gracefully

---

## Error Testing

### Test Invalid Inputs

1. **No Shapefile**
   - Create project without shapefile
   - Try to run analysis
   - Expected: Error: "Project geometry/bounds not set"

2. **Invalid Date Range**
   - Start date after end date
   - Future dates
   - Expected: Validation error

3. **Non-existent Project**
   - POST to /api/projects/fake_id/analysis/run/
   - Expected: 404 Not Found

4. **Missing Token**
   - Call API without Authorization header
   - Expected: 403 Forbidden

5. **Invalid File Upload**
   - Upload non-shapefile file
   - Expected: Error message

---

## Browser Testing

Test on multiple browsers:
- [ ] Chrome (latest)
- [ ] Firefox (latest)
- [ ] Safari (latest)
- [ ] Edge (latest)
- [ ] Mobile Chrome
- [ ] Mobile Safari

Expected: UI works, no console errors

---

## Database Testing

### Check Data Integrity
```bash
# Django shell
python manage.py shell

# Check projects
from api.models import Project
Project.objects.all().count()

# Check analyses
from api.models import Analysis
Analysis.objects.all().count()

# Check afforestation detections
from api.models import AfforestationDetection
AfforestationDetection.objects.all().count()
```

### Verify Data Storage
```bash
# In Django shell
p = Project.objects.first()
print(f"Project: {p.name}")
print(f"Area: {p.area_hectares} hectares")
print(f"Bounds: {p.bounds}")

a = Analysis.objects.first()
print(f"NDVI: {a.ndvi}")
print(f"Health Score: {a.health_score}")
```

---

## Integration Testing

### End-to-End Workflow

1. **User Creation**
   ```bash
   python manage.py createsuperuser
   # Or via admin panel
   ```

2. **Project Creation**
   - Create via dashboard button
   - Verify in database
   - Check in API response

3. **Shapefile Creation**
   - Create via area method
   - Verify bounds in database
   - Check area calculation

4. **Analysis Execution**
   - Run analysis
   - Verify results in database
   - Check historical data

5. **Afforestation Detection**
   - Run detection
   - Verify in database
   - Check comparison logic

6. **Visualization**
   - Load chart data via API
   - Render chart in frontend
   - Verify time-series

---

## Monitoring & Logs

### Check Server Logs
```bash
# Django development server logs show:
# - Request processing time
# - Database queries
# - GEE API calls
# - Error messages
```

### GEE Query Logging
```python
# Check gee_utils.py for logging output
import logging
logging.getLogger('gee_utils')
```

### Database Queries
```bash
# In Django shell with settings
from django.db import connection
from django.test.utils import CaptureQueriesContext

with CaptureQueriesContext(connection) as context:
    # Your code here
    pass
print(f"Queries: {context.captured_queries}")
```

---

## Common Issues & Solutions

### Issue: GEE timeout
**Solution**: Use smaller area or shorter date range

### Issue: Database locked
**Solution**: Restart PostgreSQL service

### Issue: Charts not rendering
**Solution**: Check browser console for JS errors

### Issue: Token expired
**Solution**: Log out and log back in

### Issue: Shapefile not found
**Solution**: Ensure .shp, .shx, .dbf all uploaded

---

## Test Results Template

Use this to document test results:

```
Test Date: [Date]
Tester: [Name]
System: [OS, Browser, Python version]

Dashboard
[✓/✗] Stats display correctly
[✓/✗] Map renders
[✓/✗] Charts load

Projects
[✓/✗] Create works
[✓/✗] List displays
[✓/✗] Delete functional

Analysis
[✓/✗] Runs successfully
[✓/✗] Metrics calculated
[✓/✗] Results persist

Afforestation
[✓/✗] Detection runs
[✓/✗] Compares periods
[✓/✗] Shows results

Overall: [PASS/FAIL]
Notes:
```

---

## Automated Testing (Future)

To add automated tests:
```bash
# Create tests/test_views.py
python manage.py test api.tests
```

---

## Sign-Off

Once all tests pass:

- [ ] All features functional
- [ ] No console errors
- [ ] API responses correct
- [ ] Database data valid
- [ ] Performance acceptable
- [ ] Ready for production

---

**System is ready when all checkmarks are complete! 🎉**
