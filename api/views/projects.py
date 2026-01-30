from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from ..models import Project
from ..serializers import ProjectSerializer
import time


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def projects_view(request):
    """Handle GET (retrieve projects) and POST (create project) requests"""
    
    if request.method == 'GET':
        # Get user's projects
        if not request.user.is_authenticated:
            return Response([])
        
        projects = Project.objects.filter(user=request.user)
        serializer = ProjectSerializer(projects, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Create a new project - requires authentication
        if not request.user.is_authenticated:
            return Response({
                'success': False,
                'error': 'Authentication required to create projects'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        user = request.user
        name = request.data.get('name')
        location = request.data.get('location')
        description = request.data.get('description', '')
        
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
            description=description,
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
