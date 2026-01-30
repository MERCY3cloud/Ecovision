"""
API endpoints for data visualization
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
import logging

from api.models import Project, Analysis
from api.visualization import VisualizationService

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_analysis_visualization(request, project_id, analysis_id):
    """
    Get visualization graphs for a specific analysis
    Returns: {'dashboard_image': base64_png, 'radar_chart': base64_png}
    """
    try:
        project = Project.objects.get(id=project_id)
        analysis = Analysis.objects.get(id=analysis_id, project=project)
        
        # Convert analysis to dict
        analysis_data = {
            'ndvi': analysis.ndvi,
            'evi': analysis.evi,
            'chlorophyll_index': analysis.chlorophyll_index,
            'plant_water_moisture': analysis.plant_water_moisture,
            'soil_moisture_index': analysis.soil_moisture_index,
            'crop_greenness': analysis.crop_greenness,
            'rainfall': analysis.rainfall,
            'ground_temperature': analysis.ground_temperature,
            'health_score': analysis.health_score,
            'trees_survival_rate': analysis.trees_survival_rate,
            'data_source': f'Analysis #{analysis.id} - {analysis.created_at.strftime("%Y-%m-%d")}',
            'analysis_date': analysis.created_at.isoformat(),
        }
        
        # Generate visualizations
        logger.info(f"Generating visualizations for analysis {analysis_id}")
        
        dashboard = VisualizationService.create_summary_dashboard(analysis_data)
        radar = VisualizationService.create_radar_chart(analysis_data)
        
        return Response({
            'success': True,
            'dashboard_image': f'data:image/png;base64,{dashboard}',
            'radar_chart': f'data:image/png;base64,{radar}',
            'analysis_id': analysis_id,
        })
        
    except Project.DoesNotExist:
        return Response({'error': 'Project not found'}, status=status.HTTP_404_NOT_FOUND)
    except Analysis.DoesNotExist:
        return Response({'error': 'Analysis not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error generating visualization: {e}")
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_project_visualizations(request, project_id):
    """
    Get latest analysis visualization for a project
    """
    try:
        project = Project.objects.get(id=project_id)
        
        # Get latest analysis
        analysis = Analysis.objects.filter(project=project).order_by('-created_at').first()
        
        if not analysis:
            return Response({'error': 'No analyses found for this project'}, 
                          status=status.HTTP_404_NOT_FOUND)
        
        # Convert to dict
        analysis_data = {
            'ndvi': analysis.ndvi,
            'evi': analysis.evi,
            'chlorophyll_index': analysis.chlorophyll_index,
            'plant_water_moisture': analysis.plant_water_moisture,
            'soil_moisture_index': analysis.soil_moisture_index,
            'crop_greenness': analysis.crop_greenness,
            'rainfall': analysis.rainfall,
            'ground_temperature': analysis.ground_temperature,
            'health_score': analysis.health_score,
            'trees_survival_rate': analysis.trees_survival_rate,
            'data_source': f'Latest Analysis - {analysis.created_at.strftime("%Y-%m-%d")}',
            'analysis_date': analysis.created_at.isoformat(),
            'sentinel2_images': 45,  # Example
        }
        
        logger.info(f"Generating visualizations for project {project_id}")
        
        dashboard = VisualizationService.create_summary_dashboard(analysis_data)
        radar = VisualizationService.create_radar_chart(analysis_data)
        
        return Response({
            'success': True,
            'dashboard_image': f'data:image/png;base64,{dashboard}',
            'radar_chart': f'data:image/png;base64,{radar}',
            'analysis_id': analysis.id,
            'analysis_date': analysis.created_at.isoformat(),
        })
        
    except Project.DoesNotExist:
        return Response({'error': 'Project not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error generating visualization: {e}")
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_comparison_visualization(request, project_id):
    """
    Get comparison chart across all analyses for a project
    """
    try:
        project = Project.objects.get(id=project_id)
        
        # Get all analyses
        analyses = Analysis.objects.filter(project=project).order_by('created_at')
        
        if analyses.count() < 2:
            return Response({'error': 'At least 2 analyses required for comparison'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Convert to list of dicts
        analyses_data = []
        for a in analyses:
            analyses_data.append({
                'ndvi': a.ndvi,
                'evi': a.evi,
                'plant_water_moisture': a.plant_water_moisture,
                'soil_moisture_index': a.soil_moisture_index,
            })
        
        logger.info(f"Generating comparison visualization for {len(analyses)} analyses")
        
        comparison = VisualizationService.create_index_comparison(analyses_data)
        
        return Response({
            'success': True,
            'comparison_image': f'data:image/png;base64,{comparison}',
            'analysis_count': len(analyses_data),
        })
        
    except Project.DoesNotExist:
        return Response({'error': 'Project not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error generating comparison: {e}")
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
