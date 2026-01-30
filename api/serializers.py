from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Analysis, TrainingDataset, MLModel, AfforestationDetection


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class ProjectSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(format='%Y-%m-%dT%H:%M:%S.%fZ', read_only=True)
    shapefile_url = serializers.SerializerMethodField()
    
    class Meta:
        model = Project
        fields = ['id', 'name', 'location', 'status', 'created_at', 'shapefile', 
                  'shapefile_url', 'shapefile_metadata', 'area_hectares', 'bounds', 'geometry']
        read_only_fields = ['id', 'created_at', 'shapefile_url']
    
    def get_shapefile_url(self, obj):
        if obj.shapefile:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.shapefile.url)
            return obj.shapefile.url
        return None


class AnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Analysis
        fields = [
            'id', 'project', 'analysis_date', 'analysis_type', 'start_date', 'end_date',
            'ndvi', 'evi', 'savi', 'ndmi', 
            'crop_greenness', 'chlorophyll_index', 'plant_water_moisture', 'soil_moisture_index',
            'rainfall', 'ground_temperature',
            'health_score', 'trees_survival_rate', 'metadata'
        ]
        read_only_fields = ['id', 'analysis_date']


class AfforestationDetectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AfforestationDetection
        fields = [
            'id', 'project', 'detection_date',
            'period_1_start', 'period_1_end',
            'period_2_start', 'period_2_end',
            'afforestation_detected', 'ndvi_change', 'percentage_afforested', 'analysis_data'
        ]
        read_only_fields = ['id', 'detection_date']


class TrainingDatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingDataset
        fields = ['job_id', 'status', 'created_at', 'completed_at', 
                  'region', 'date_range', 'sample_count', 'dataset_path']
        read_only_fields = ['job_id', 'created_at', 'completed_at']


class MLModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModel
        fields = ['job_id', 'dataset', 'status', 'created_at', 'completed_at',
                  'model_type', 'hyperparameters', 'metrics', 'model_path']
        read_only_fields = ['job_id', 'created_at', 'completed_at']


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class SignUpSerializer(serializers.Serializer):
    name = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
