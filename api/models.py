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
    
    # Forest health metrics
    ndvi = models.FloatField(default=0.0)
    evi = models.FloatField(default=0.0)
    savi = models.FloatField(default=0.0)
    ndmi = models.FloatField(default=0.0)
    health_score = models.FloatField(default=0.0)
    trees_survival_rate = models.FloatField(default=0.0)
    
    # Additional metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-analysis_date']
    
    def __str__(self):
        return f"Analysis for {self.project.name} on {self.analysis_date}"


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
