from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from ..models import Project
from ..serializers import ProjectSerializer
import time


@api_view(['GET'])
@permission_classes([AllowAny])  # Allow unauthenticated users, return empty list
def get_projects(request):
    """Get user's projects"""
    # If user is not authenticated, return empty list
    if not request.user.is_authenticated:
        return Response([])
    
    projects = Project.objects.filter(user=request.user)
    serializer = ProjectSerializer(projects, many=True)
    
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_project(request):
    """Create a new project"""
    user = request.user
    
    name = request.data.get('name')
    location = request.data.get('location')
    
    if not name or not location:
        return Response({
            'success': False,
            'error': 'Project name and location are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Create project with auto-generated ID
    project_id = f"project_{int(time.time() * 1000)}"
    project = Project.objects.create(
        id=project_id,
        user=user,
        name=name,
        location=location,
        status='processing'
    )
    
    serializer = ProjectSerializer(project)
    
    return Response({
        'success': True,
        'data': serializer.data
    }, status=status.HTTP_201_CREATED)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_project(request, project_id):
    """Delete a project"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        project.delete()
        
        return Response({
            'success': True,
            'message': 'Project deleted successfully'
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)
