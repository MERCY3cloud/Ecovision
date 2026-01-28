from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from ..models import Project


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_report(request, project_id):
    """Generate a report for a project"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        
        return Response({
            'success': True,
            'data': {
                'report_id': f'report_{project_id}',
                'status': 'generated'
            }
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_pdf(request, project_id):
    """Download PDF report"""
    user = request.user
    
    return Response({
        'success': True,
        'message': 'PDF generation not yet implemented'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_csv(request, project_id):
    """Download CSV report"""
    user = request.user
    
    return Response({
        'success': True,
        'message': 'CSV generation not yet implemented'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_geotiff(request, project_id):
    """Download GeoTIFF report"""
    user = request.user
    
    return Response({
        'success': True,
        'message': 'GeoTIFF generation not yet implemented'
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_comparison(request, project_id):
    """Generate comparison report"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        
        return Response({
            'success': True,
            'data': {
                'comparison_id': f'comparison_{project_id}',
                'status': 'generated'
            }
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)
