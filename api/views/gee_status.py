"""
GEE Status API endpoint - shows if GEE is working and provides solutions
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
import logging
import os
import json
from pathlib import Path

logger = logging.getLogger(__name__)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def gee_status(request):
    """
    Check GEE authentication status and return diagnostics
    """
    try:
        import ee
        
        status_info = {
            'authenticated': False,
            'project': None,
            'can_access_sentinel2': False,
            'can_access_modis': False,
            'can_access_chirps': False,
            'errors': [],
            'solutions': []
        }
        
        # Check credentials file
        creds_file = Path.home() / '.config' / 'earthengine' / 'credentials'
        if not creds_file.exists():
            status_info['errors'].append('GEE credentials file not found')
            status_info['solutions'].append('Run: python -m earthengine authenticate')
            return Response(status_info)
        
        # Parse credentials
        try:
            with open(creds_file, 'r') as f:
                creds = json.load(f)
                status_info['project'] = creds.get('project_id')
        except Exception as e:
            status_info['errors'].append(f'Could not read credentials: {str(e)}')
        
        # Try to initialize
        try:
            ee.Initialize(project=status_info['project'] or 'ee-ecovisioner')
            status_info['authenticated'] = True
        except Exception as e:
            error_str = str(e)
            status_info['errors'].append(error_str)
            
            if 'no project found' in error_str.lower():
                status_info['solutions'].append('Go to: https://code.earthengine.google.com/')
                status_info['solutions'].append('Create/select a Cloud Project')
                status_info['solutions'].append('Then try again')
            
            # Try without project anyway
            try:
                ee.Initialize()
                status_info['authenticated'] = True
                status_info['errors'] = []  # Clear errors if it works
            except:
                pass
        
        # Test data access
        if status_info['authenticated']:
            try:
                s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED').limit(1)
                s2.size().getInfo()
                status_info['can_access_sentinel2'] = True
            except Exception as e:
                status_info['errors'].append(f'Cannot access Sentinel-2: {str(e)[:100]}')
            
            try:
                modis = ee.ImageCollection('MODIS/061/MOD11A2').limit(1)
                modis.size().getInfo()
                status_info['can_access_modis'] = True
            except Exception as e:
                status_info['errors'].append(f'Cannot access MODIS: {str(e)[:100]}')
            
            try:
                chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD').limit(1)
                chirps.size().getInfo()
                status_info['can_access_chirps'] = True
            except Exception as e:
                status_info['errors'].append(f'Cannot access CHIRPS: {str(e)[:100]}')
        
        status_info['working'] = (status_info['authenticated'] and 
                                 status_info['can_access_sentinel2'] and
                                 status_info['can_access_modis'] and
                                 status_info['can_access_chirps'])
        
        if not status_info['working']:
            status_info['solutions'].append('If problems persist: https://code.earthengine.google.com/')
        
        return Response(status_info)
        
    except Exception as e:
        return Response({
            'error': str(e),
            'working': False,
            'solutions': ['Contact support with the error message above']
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
