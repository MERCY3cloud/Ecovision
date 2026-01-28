from django.contrib import admin
from .models import Project, Analysis, TrainingDataset, MLModel


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'user', 'location', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'location', 'user__username']


@admin.register(Analysis)
class AnalysisAdmin(admin.ModelAdmin):
    list_display = ['id', 'project', 'analysis_date', 'health_score', 'ndvi']
    list_filter = ['analysis_date']
    search_fields = ['project__name']


@admin.register(TrainingDataset)
class TrainingDatasetAdmin(admin.ModelAdmin):
    list_display = ['job_id', 'user', 'status', 'sample_count', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['job_id', 'user__username']


@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    list_display = ['job_id', 'user', 'model_type', 'status', 'created_at']
    list_filter = ['status', 'model_type', 'created_at']
    search_fields = ['job_id', 'user__username']
