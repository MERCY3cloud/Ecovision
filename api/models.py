from django.db import models
from django.contrib.auth.models import User


class Project(models.Model):
    """Project model for forest monitoring"""
    STATUS_CHOICES = [
        ('processing', 'Processing'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    ]
    
    id = models.CharField(max_length=100, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='processing')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Shapefile upload fields
    shapefile = models.FileField(upload_to='shapefiles/', null=True, blank=True)
    shapefile_metadata = models.JSONField(default=dict, blank=True)
    area_hectares = models.FloatField(null=True, blank=True)
    bounds = models.JSONField(default=dict, blank=True)  # Store bounding box coordinates
    geometry = models.JSONField(default=dict, blank=True)  # Store GeoJSON geometry
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.user.username}"


class Analysis(models.Model):
    """Analysis results for a project"""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='analyses')
    analysis_date = models.DateTimeField(auto_now_add=True)
    analysis_type = models.CharField(max_length=50, default='comprehensive')
    
    # Vegetation indices
    ndvi = models.FloatField(default=0.0)  # Normalized Difference Vegetation Index
    evi = models.FloatField(default=0.0)   # Enhanced Vegetation Index
    savi = models.FloatField(default=0.0)  # Soil-Adjusted Vegetation Index
    ndmi = models.FloatField(default=0.0)  # Normalized Difference Moisture Index
    
    # Agricultural/Environmental metrics
    crop_greenness = models.FloatField(default=0.0)  # Crop greenness index
    chlorophyll_index = models.FloatField(default=0.0)  # Chlorophyll content index
    plant_water_moisture = models.FloatField(default=0.0)  # Plant water stress index
    soil_moisture_index = models.FloatField(default=0.0)  # Soil moisture from SAI
    
    # Climate/Weather data
    rainfall = models.FloatField(default=0.0)  # Rainfall in mm
    ground_temperature = models.FloatField(default=0.0)  # Temperature in Celsius
    
    # Forest health metrics
    health_score = models.FloatField(default=0.0)
    trees_survival_rate = models.FloatField(default=0.0)
    
    # Analysis date range
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Additional metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-analysis_date']
    
    def __str__(self):
        return f"Analysis for {self.project.name} on {self.analysis_date}"


class AfforestationDetection(models.Model):
    """Afforestation detection results comparing two time periods"""
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='afforestation_detections')
    detection_date = models.DateTimeField(auto_now_add=True)
    
    # Time period 1 (baseline)
    period_1_start = models.DateField()
    period_1_end = models.DateField()
    
    # Time period 2 (comparison)
    period_2_start = models.DateField()
    period_2_end = models.DateField()
    
    # Detection results
    afforestation_detected = models.BooleanField(default=False)
    ndvi_change = models.FloatField(default=0.0)
    percentage_afforested = models.FloatField(default=0.0)
    
    # Metadata
    analysis_data = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-detection_date']
    
    def __str__(self):
        return f"Afforestation Detection for {self.project.name}"


class TrainingDataset(models.Model):
    """ML training dataset"""
    job_id = models.CharField(max_length=100, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='datasets')
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True)
    
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Dataset metadata
    region = models.JSONField(default=dict)
    date_range = models.JSONField(default=dict)
    sample_count = models.IntegerField(default=0)
    
    # File paths
    dataset_path = models.CharField(max_length=500, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Dataset {self.job_id} - {self.status}"


class MLModel(models.Model):
    """ML model training results"""
    job_id = models.CharField(max_length=100, primary_key=True)
    dataset = models.ForeignKey(TrainingDataset, on_delete=models.CASCADE, related_name='models')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ml_models')
    
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Model configuration
    model_type = models.CharField(max_length=50, default='random_forest')
    hyperparameters = models.JSONField(default=dict)
    
    # Metrics
    metrics = models.JSONField(default=dict)
    
    # File paths
    model_path = models.CharField(max_length=500, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Model {self.job_id} - {self.status}"
