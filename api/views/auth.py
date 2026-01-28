from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate, logout, login as auth_login
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import redirect
from django.http import HttpResponseRedirect
import os
import time


@api_view(['GET'])
@permission_classes([AllowAny])
def ping(request):
    """Health check endpoint"""
    ping_message = os.environ.get('PING_MESSAGE', 'ping')
    return Response({'message': ping_message})


@api_view(['GET'])
@permission_classes([AllowAny])
def demo(request):
    """Demo endpoint"""
    return Response({'message': 'Hello from Django API'})


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """Handle user login"""
    # Accept both username and email
    username_or_email = request.data.get('username') or request.data.get('email')
    password = request.data.get('password')
    
    if not username_or_email or not password:
        return Response({
            'success': False,
            'error': 'Username/email and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Try to find user by username or email
    user = None
    try:
        # First try as username
        user = User.objects.get(username=username_or_email)
    except User.DoesNotExist:
        # Then try as email
        try:
            user = User.objects.get(email=username_or_email)
        except User.DoesNotExist:
            pass
    
    if user and user.check_password(password):
        # Log the user in using Django sessions
        auth_login(request, user)
        
        # Redirect to dashboard
        return HttpResponseRedirect('/dashboard')
    else:
        return Response({
            'success': False,
            'error': 'Invalid username/email or password'
        }, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
@permission_classes([AllowAny])
def signup_view(request):
    """Handle user registration"""
    name = request.data.get('name') or request.data.get('full_name')
    email = request.data.get('email')
    username = request.data.get('username') or email
    password = request.data.get('password')
    
    if not email or not password:
        return Response({
            'success': False,
            'error': 'Email and password are required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Check if user already exists
    if User.objects.filter(email=email).exists():
        return Response({
            'success': False,
            'error': 'User with this email already exists'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(username=username).exists():
        return Response({
            'success': False,
            'error': 'Username already taken'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Create user
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=name or ''
    )
    
    # Log the user in
    auth_login(request, user)
    
    # Redirect to dashboard
    return HttpResponseRedirect('/dashboard')


@api_view(['POST'])
@permission_classes([AllowAny])
def verify_token_view(request):
    """Verify authentication token"""
    token = request.data.get('token')
    
    if not token:
        return Response({
            'success': False,
            'error': 'Token is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Simple token validation (in production, use proper JWT validation)
    try:
        parts = token.split('_')
        if len(parts) >= 2 and parts[0] == 'token':
            user_id = int(parts[1])
            user = User.objects.get(id=user_id)
            
            return Response({
                'success': True,
                'user': {
                    'id': str(user.id),
                    'name': user.get_full_name() or user.username,
                    'email': user.email
                }
            })
    except (ValueError, User.DoesNotExist):
        pass
    
    return Response({
        'success': False,
        'error': 'Invalid token'
    }, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def logout_view(request):
    """Handle user logout"""
    logout(request)
    return redirect('/')
