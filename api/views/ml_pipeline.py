from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from ..models import TrainingDataset, MLModel
from ..serializers import TrainingDatasetSerializer, MLModelSerializer
import time
import random


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def fetch_satellite_data(request):
    """Fetch satellite data for ML pipeline"""
    user = request.user
    
    return Response({
        'success': True,
        'data': {
            'job_id': f'fetch_{int(time.time() * 1000)}',
            'status': 'processing'
        }
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_training_dataset(request):
    """Generate training dataset"""
    user = request.user
    
    region = request.data.get('region', {})
    date_range = request.data.get('date_range', {})
    
    # Create dataset
    job_id = f'dataset_{int(time.time() * 1000)}'
    dataset = TrainingDataset.objects.create(
        job_id=job_id,
        user=user,
        status='processing',
        region=region,
        date_range=date_range,
        sample_count=0
    )
    
    serializer = TrainingDatasetSerializer(dataset)
    
    return Response({
        'success': True,
        'data': serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_job_status(request, job_id):
    """Get job status"""
    user = request.user
    
    # Check dataset
    try:
        dataset = TrainingDataset.objects.get(job_id=job_id, user=user)
        return Response({
            'success': True,
            'data': {
                'job_id': job_id,
                'status': dataset.status,
                'type': 'dataset'
            }
        })
    except TrainingDataset.DoesNotExist:
        pass
    
    # Check model
    try:
        model = MLModel.objects.get(job_id=job_id, user=user)
        return Response({
            'success': True,
            'data': {
                'job_id': job_id,
                'status': model.status,
                'type': 'model'
            }
        })
    except MLModel.DoesNotExist:
        pass
    
    return Response({
        'success': False,
        'error': 'Job not found'
    }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_training_dataset(request, job_id):
    """Get training dataset details"""
    user = request.user
    
    try:
        dataset = TrainingDataset.objects.get(job_id=job_id, user=user)
        serializer = TrainingDatasetSerializer(dataset)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
    except TrainingDataset.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Dataset not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_dataset_samples(request, job_id):
    """Get dataset samples"""
    user = request.user
    
    try:
        dataset = TrainingDataset.objects.get(job_id=job_id, user=user)
        
        # Generate sample data
        samples = []
        for i in range(10):
            samples.append({
                'id': f'sample_{i}',
                'ndvi': round(0.5 + random.random() * 0.4, 2),
                'evi': round(0.4 + random.random() * 0.4, 2),
                'label': random.choice(['healthy', 'stressed', 'dead'])
            })
        
        return Response({
            'success': True,
            'data': samples
        })
    except TrainingDataset.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Dataset not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def train_model(request):
    """Train ML model"""
    user = request.user
    
    dataset_id = request.data.get('dataset_id')
    model_type = request.data.get('model_type', 'random_forest')
    hyperparameters = request.data.get('hyperparameters', {})
    
    try:
        dataset = TrainingDataset.objects.get(job_id=dataset_id, user=user)
        
        # Create model
        job_id = f'model_{int(time.time() * 1000)}'
        model = MLModel.objects.create(
            job_id=job_id,
            dataset=dataset,
            user=user,
            status='training',
            model_type=model_type,
            hyperparameters=hyperparameters
        )
        
        serializer = MLModelSerializer(model)
        
        return Response({
            'success': True,
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)
    except TrainingDataset.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Dataset not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_model_metrics(request, job_id):
    """Get model training metrics"""
    user = request.user
    
    try:
        model = MLModel.objects.get(job_id=job_id, user=user)
        
        # Generate sample metrics
        metrics = {
            'accuracy': round(0.85 + random.random() * 0.1, 3),
            'precision': round(0.82 + random.random() * 0.1, 3),
            'recall': round(0.80 + random.random() * 0.1, 3),
            'f1_score': round(0.83 + random.random() * 0.1, 3),
        }
        
        return Response({
            'success': True,
            'data': {
                'job_id': job_id,
                'metrics': metrics,
                'status': model.status
            }
        })
    except MLModel.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Model not found'
        }, status=status.HTTP_404_NOT_FOUND)
