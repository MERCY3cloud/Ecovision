"""
URL configuration for API endpoints
"""
from django.urls import path
from .views.auth import ping, demo, login_view, signup_view, verify_token_view, logout_view
from .views.projects import projects_view, delete_project
from .views.analysis import (
    run_analysis, get_project_analyses, get_analysis_detail,
    detect_afforestation_view, get_afforestation_detections,
    upload_shapefile, create_shapefile_from_bounds, create_shapefile_from_area,
    list_available_shapefiles, get_graph_data, analysis_view
)
from .views.gee_status import gee_status
from .views.visualization import (
    get_analysis_visualization, get_project_visualizations, get_comparison_visualization
)
from .views.satellite import (
    project_upload, get_project_details, get_project_analyses,
    get_time_series, refresh_analysis, generate_insights
)
from .views.reports import (
    generate_report, download_pdf, download_csv, 
    download_geotiff, generate_comparison
)
from .views.assistant import ai_assistant
from .views.ml_pipeline import (
    fetch_satellite_data, generate_training_dataset, get_job_status,
    get_training_dataset, get_dataset_samples, train_model, get_model_metrics
)

urlpatterns = [
    # Health check
    path('ping/', ping, name='ping'),
    path('demo/', demo, name='demo'),
    path('gee-status/', gee_status, name='gee_status'),
    
    # Authentication
    path('auth/login/', login_view, name='api_login'),
    path('auth/signup/', signup_view, name='api_signup'),
    path('auth/verify/', verify_token_view, name='verify_token'),
    path('auth/logout/', logout_view, name='api_logout'),
    
    # Projects
    path('projects/', projects_view, name='projects'),
    
    # Analysis
    path('analysis/', analysis_view, name='analysis'),
    
    # Visualization
    path('projects/<str:project_id>/visualization/', get_project_visualizations, name='project_visualization'),
    path('projects/<str:project_id>/analysis/<int:analysis_id>/visualization/', get_analysis_visualization, name='analysis_visualization'),
    path('projects/<str:project_id>/visualization/comparison/', get_comparison_visualization, name='comparison_visualization'),
    
    # Satellite data & analysis (upload must come before <str:project_id>)
    path('projects/upload/', project_upload, name='project_upload'),
    path('projects/<str:project_id>/', delete_project, name='delete_project'),
    path('projects/<str:project_id>/details/', get_project_details, name='project_details'),
    path('projects/<str:project_id>/analyses/', get_project_analyses, name='project_analyses'),
    
    # New comprehensive analysis endpoints
    path('projects/<str:project_id>/analysis/run/', run_analysis, name='run_analysis'),
    path('projects/<str:project_id>/analysis/<int:analysis_id>/', get_analysis_detail, name='analysis_detail'),
    path('projects/<str:project_id>/afforestation/detect/', detect_afforestation_view, name='detect_afforestation'),
    path('projects/<str:project_id>/afforestation/detections/', get_afforestation_detections, name='afforestation_detections'),
    path('projects/<str:project_id>/shapefile/upload/', upload_shapefile, name='upload_shapefile'),
    path('projects/<str:project_id>/shapefile/create-bounds/', create_shapefile_from_bounds, name='create_shapefile_bounds'),
    path('projects/<str:project_id>/shapefile/create-area/', create_shapefile_from_area, name='create_shapefile_area'),
    path('shapefiles/available/', list_available_shapefiles, name='list_shapefiles'),
    path('projects/<str:project_id>/graph-data/', get_graph_data, name='graph_data'),
    
    # Legacy satellite endpoints
    path('projects/<str:project_id>/timeseries/', get_time_series, name='time_series'),
    path('projects/<str:project_id>/refresh/', refresh_analysis, name='refresh_analysis'),
    path('projects/<str:project_id>/insights/', generate_insights, name='generate_insights'),
    
    # Reports
    path('projects/<str:project_id>/reports/generate/', generate_report, name='generate_report'),
    path('projects/<str:project_id>/reports/pdf/', download_pdf, name='download_pdf'),
    path('projects/<str:project_id>/reports/csv/', download_csv, name='download_csv'),
    path('projects/<str:project_id>/reports/geotiff/', download_geotiff, name='download_geotiff'),
    path('projects/<str:project_id>/reports/compare/', generate_comparison, name='generate_comparison'),
    
    # AI Assistant
    path('assistant/', ai_assistant, name='ai_assistant'),
    
    # ML Pipeline
    path('ml/fetch-satellite-data/', fetch_satellite_data, name='fetch_satellite_data'),
    path('ml/generate-training-dataset/', generate_training_dataset, name='generate_training_dataset'),
    path('ml/jobs/<str:job_id>/', get_job_status, name='get_job_status'),
    path('ml/datasets/<str:job_id>/', get_training_dataset, name='get_training_dataset'),
    path('ml/datasets/<str:job_id>/samples/', get_dataset_samples, name='get_dataset_samples'),
    path('ml/train-model/', train_model, name='train_model'),
    path('ml/models/<str:job_id>/metrics/', get_model_metrics, name='get_model_metrics'),
]
