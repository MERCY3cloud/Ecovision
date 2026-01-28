from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from ..models import Project, Analysis
from ..serializers import AnalysisSerializer
import random
import uuid
import os
import zipfile
import tempfile
import json
from osgeo import ogr, osr
ogr.UseExceptions()


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def project_upload(request):
    """Handle project shapefile upload"""
    user = request.user
    
    # Validate file presence
    if 'file' not in request.FILES:
        return Response({
            'success': False,
            'error': 'No file provided'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    uploaded_file = request.FILES['file']
    
    # Validate file extension
    if not uploaded_file.name.endswith('.zip'):
        return Response({
            'success': False,
            'error': 'Please upload a ZIP file containing shapefile components (.shp, .shx, .dbf, .prj)'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Save the uploaded file temporarily
        uploaded_file.seek(0)  # Reset file pointer
        
        # Extract and validate shapefile
        with tempfile.TemporaryDirectory() as temp_dir:
            # Extract ZIP file
            with zipfile.ZipFile(uploaded_file, 'r') as zip_ref:
                zip_ref.extractall(temp_dir)
            
            # Find the .shp file
            shp_files = [f for f in os.listdir(temp_dir) if f.endswith('.shp')]
            
            if not shp_files:
                return Response({
                    'success': False,
                    'error': 'No .shp file found in the uploaded ZIP'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            shp_path = os.path.join(temp_dir, shp_files[0])
            
            # Read shapefile using GDAL/OGR (more robust with problematic data)
            driver = ogr.GetDriverByName('ESRI Shapefile')
            dataSource = driver.Open(shp_path, 0)  # 0 means read-only
            
            if dataSource is None:
                return Response({
                    'success': False,
                    'error': 'Unable to open shapefile'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            layer = dataSource.GetLayer()
            feature_count = layer.GetFeatureCount()
            
            if feature_count == 0:
                return Response({
                    'success': False,
                    'error': 'Shapefile is empty'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get the first feature
            feature = layer.GetNextFeature()
            
            if feature is None:
                return Response({
                    'success': False,
                    'error': 'Unable to read shapefile features'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get geometry
            geom = feature.GetGeometryRef()
            
            if geom is None:
                return Response({
                    'success': False,
                    'error': 'No geometry found in shapefile'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Convert geometry to GeoJSON
            geojson_geometry = json.loads(geom.ExportToJson())
            
            # Calculate area in square degrees, then convert to hectares
            area_sq_degrees = geom.GetArea()
            area_hectares = round(area_sq_degrees * 111.32 * 111.32 * 100, 2)
            
            # Get bounding box
            extent = layer.GetExtent()
            bounds = {
                'minX': extent[0],
                'maxX': extent[1],
                'minY': extent[2],
                'maxY': extent[3]
            }
            
            # Get geometry type
            geom_type = geom.GetGeometryName()
            
            # Get CRS
            spatial_ref = layer.GetSpatialRef()
            crs_name = spatial_ref.GetName() if spatial_ref else 'Unknown'
            
            # Try to get location name from properties (skip date fields)
            location_name = 'Uploaded Area'
            properties_list = []
            
            layer_defn = layer.GetLayerDefn()
            for i in range(layer_defn.GetFieldCount()):
                field_defn = layer_defn.GetFieldDefn(i)
                field_name = field_defn.GetName()
                field_type = field_defn.GetType()
                
                # Skip date/datetime fields to avoid errors
                if field_type not in [ogr.OFTDate, ogr.OFTDateTime, ogr.OFTTime]:
                    properties_list.append(field_name)
                    
                    # Try to get name field
                    if field_name.lower() in ['name', 'nome', 'naam', 'nom']:
                        try:
                            field_value = feature.GetField(i)
                            if field_value:
                                location_name = str(field_value)
                        except:
                            pass
            
            # Clean up
            feature = None
            dataSource = None
            
            # Create project
            project_id = str(uuid.uuid4())
            project_name = request.data.get('name', f"Project {location_name}")
            
            project = Project.objects.create(
                id=project_id,
                user=user,
                name=project_name,
                location=location_name,
                status='processing',
                shapefile=uploaded_file,
                area_hectares=area_hectares,
                bounds=bounds,
                geometry=geojson_geometry,
                shapefile_metadata={
                    'feature_count': feature_count,
                    'geometry_type': geom_type,
                    'crs': crs_name,
                    'properties': properties_list
                }
            )
            
            # Create initial analysis
            Analysis.objects.create(
                project=project,
                ndvi=round(0.65 + random.random() * 0.2, 2),
                evi=round(0.55 + random.random() * 0.2, 2),
                savi=round(0.60 + random.random() * 0.2, 2),
                ndmi=round(0.50 + random.random() * 0.2, 2),
                health_score=round(70 + random.random() * 25, 2),
                trees_survival_rate=round(85 + random.random() * 10, 2),
            )
            
            return Response({
                'success': True,
                'message': 'Shapefile uploaded successfully',
                'data': {
                    'project_id': project.id,
                    'name': project.name,
                    'location': project.location,
                    'area_hectares': area_hectares,
                    'bounds': bounds,
                    'geometry': geojson_geometry
                }
            }, status=status.HTTP_201_CREATED)
                
    except zipfile.BadZipFile:
        return Response({
            'success': False,
            'error': 'Invalid ZIP file'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        import traceback
        print(f"Error processing shapefile: {str(e)}")
        print(traceback.format_exc())
        return Response({
            'success': False,
            'error': f'Error processing shapefile: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_project_details(request, project_id):
    """Get detailed project information"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        
        # Get latest analysis
        latest_analysis = project.analyses.first()
        
        return Response({
            'success': True,
            'data': {
                'id': project.id,
                'name': project.name,
                'location': project.location,
                'status': project.status,
                'health_metrics': {
                    'ndvi': latest_analysis.ndvi if latest_analysis else 0.75,
                    'evi': latest_analysis.evi if latest_analysis else 0.65,
                    'savi': latest_analysis.savi if latest_analysis else 0.70,
                    'ndmi': latest_analysis.ndmi if latest_analysis else 0.60,
                    'health_score': latest_analysis.health_score if latest_analysis else 85,
                    'trees_survival_rate': latest_analysis.trees_survival_rate if latest_analysis else 92,
                } if latest_analysis else None
            }
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_project_analyses(request, project_id):
    """Get all analyses for a project"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        analyses = project.analyses.all()
        serializer = AnalysisSerializer(analyses, many=True)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_time_series(request, project_id):
    """Get time series data for a project"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        
        # Generate sample time series data
        time_series = []
        for i in range(12):
            time_series.append({
                'date': f'2025-{i+1:02d}-01',
                'ndvi': round(0.65 + random.random() * 0.2, 2),
                'evi': round(0.55 + random.random() * 0.2, 2),
            })
        
        return Response({
            'success': True,
            'data': time_series
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def refresh_analysis(request, project_id):
    """Refresh analysis for a project"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        
        # Create new analysis
        analysis = Analysis.objects.create(
            project=project,
            ndvi=round(0.65 + random.random() * 0.2, 2),
            evi=round(0.55 + random.random() * 0.2, 2),
            savi=round(0.60 + random.random() * 0.2, 2),
            ndmi=round(0.50 + random.random() * 0.2, 2),
            health_score=round(70 + random.random() * 25, 2),
            trees_survival_rate=round(85 + random.random() * 10, 2),
        )
        
        serializer = AnalysisSerializer(analysis)
        
        return Response({
            'success': True,
            'data': serializer.data
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_insights(request, project_id):
    """Generate AI insights for a project"""
    user = request.user
    
    try:
        project = Project.objects.get(id=project_id, user=user)
        
        return Response({
            'success': True,
            'data': {
                'insights': [
                    'Forest health shows positive trend over the last 6 months',
                    'NDVI values indicate healthy vegetation growth',
                    'Consider monitoring moisture levels in the northern section',
                ]
            }
        })
    except Project.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Project not found'
        }, status=status.HTTP_404_NOT_FOUND)
