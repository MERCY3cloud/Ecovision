"""
Shapefile management utilities for handling and generating shapefiles
"""
import os
import json
import logging
from typing import Dict, Tuple, List, Any
from shapely.geometry import Polygon, Point, box
from shapely.ops import transform
import shapefile
from pyproj import Transformer
import geopandas as gpd
from pathlib import Path

logger = logging.getLogger(__name__)

SHAPEFILE_DIR = 'media/shapefiles/'


class ShapefileManager:
    """
    Manages creation, reading, and processing of shapefiles
    """
    
    @staticmethod
    def ensure_shapefile_dir():
        """Ensure shapefile directory exists"""
        Path(SHAPEFILE_DIR).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def parse_shapefile(shapefile_path: str) -> Dict[str, Any]:
        """
        Parse existing shapefile and extract geometry information
        
        Args:
            shapefile_path: Path to .shp file
        
        Returns:
            Dict with geometry and metadata
        """
        try:
            ShapefileManager.ensure_shapefile_dir()
            
            # Read shapefile using geopandas
            gdf = gpd.read_file(shapefile_path)
            
            # Get bounds and geometry
            bounds = gdf.total_bounds  # [minx, miny, maxx, maxy]
            
            # Convert to GeoJSON
            geojson = json.loads(gdf.to_json())
            
            # Calculate area in hectares (assuming EPSG:4326)
            gdf_projected = gdf.to_crs('EPSG:3857')  # Web Mercator for area calculation
            area_sqm = gdf_projected.geometry.area.sum()
            area_hectares = area_sqm / 10000
            
            result = {
                'success': True,
                'bounds': {
                    'minx': float(bounds[0]),
                    'miny': float(bounds[1]),
                    'maxx': float(bounds[2]),
                    'maxy': float(bounds[3]),
                    'coordinates': [
                        [float(bounds[0]), float(bounds[1])],
                        [float(bounds[2]), float(bounds[1])],
                        [float(bounds[2]), float(bounds[3])],
                        [float(bounds[0]), float(bounds[3])],
                        [float(bounds[0]), float(bounds[1])]
                    ]
                },
                'geojson': geojson,
                'area_hectares': float(area_hectares),
                'feature_count': len(gdf)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error parsing shapefile: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def create_shapefile_from_bounds(bounds: Dict, project_name: str) -> Dict[str, Any]:
        """
        Create a shapefile from bounding box coordinates
        
        Args:
            bounds: Dict with 'coordinates' key containing [[lon, lat], ...]
            project_name: Name for the shapefile
        
        Returns:
            Dict with file path and geometry info
        """
        try:
            ShapefileManager.ensure_shapefile_dir()
            
            coords = bounds.get('coordinates', [])
            if not coords or len(coords) < 4:
                return {
                    'success': False,
                    'error': 'Invalid coordinates provided'
                }
            
            # Create polygon from coordinates
            polygon = Polygon(coords)
            
            # Create GeoDataFrame
            gdf = gpd.GeoDataFrame(
                {'name': [project_name]},
                geometry=[polygon],
                crs='EPSG:4326'
            )
            
            # Save shapefile
            file_path = os.path.join(SHAPEFILE_DIR, f'{project_name}.shp')
            gdf.to_file(file_path)
            
            # Calculate area
            gdf_projected = gdf.to_crs('EPSG:3857')
            area_sqm = gdf_projected.geometry.area.sum()
            area_hectares = area_sqm / 10000
            
            return {
                'success': True,
                'shapefile_path': file_path,
                'area_hectares': float(area_hectares),
                'bounds': {
                    'coordinates': coords,
                    'minx': min(c[0] for c in coords),
                    'miny': min(c[1] for c in coords),
                    'maxx': max(c[0] for c in coords),
                    'maxy': max(c[1] for c in coords)
                }
            }
        
        except Exception as e:
            logger.error(f"Error creating shapefile from bounds: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def create_shapefile_from_area(latitude: float, longitude: float, 
                                  radius_km: float, project_name: str) -> Dict[str, Any]:
        """
        Create a circular shapefile from center point and radius
        
        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius_km: Radius in kilometers
            project_name: Name for the shapefile
        
        Returns:
            Dict with file path and geometry info
        """
        try:
            ShapefileManager.ensure_shapefile_dir()
            
            # Create point
            point = Point(longitude, latitude)
            
            # Buffer the point (convert km to degrees approximately)
            # 1 degree ≈ 111 km at equator
            buffer_degrees = radius_km / 111.0
            buffered = point.buffer(buffer_degrees)
            
            # Create GeoDataFrame
            gdf = gpd.GeoDataFrame(
                {'name': [project_name], 'radius_km': [radius_km]},
                geometry=[buffered],
                crs='EPSG:4326'
            )
            
            # Save shapefile
            file_path = os.path.join(SHAPEFILE_DIR, f'{project_name}.shp')
            gdf.to_file(file_path)
            
            # Get bounds
            bounds = buffered.bounds
            
            # Calculate area
            gdf_projected = gdf.to_crs('EPSG:3857')
            area_sqm = gdf_projected.geometry.area.sum()
            area_hectares = area_sqm / 10000
            
            return {
                'success': True,
                'shapefile_path': file_path,
                'area_hectares': float(area_hectares),
                'bounds': {
                    'center': [longitude, latitude],
                    'radius_km': radius_km,
                    'minx': float(bounds[0]),
                    'miny': float(bounds[1]),
                    'maxx': float(bounds[2]),
                    'maxy': float(bounds[3]),
                    'coordinates': [
                        [float(bounds[0]), float(bounds[1])],
                        [float(bounds[2]), float(bounds[1])],
                        [float(bounds[2]), float(bounds[3])],
                        [float(bounds[0]), float(bounds[3])],
                        [float(bounds[0]), float(bounds[1])]
                    ]
                }
            }
        
        except Exception as e:
            logger.error(f"Error creating shapefile from area: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def create_shapefile_from_polygon(vertices: List[Tuple[float, float]], 
                                     project_name: str) -> Dict[str, Any]:
        """
        Create a shapefile from a list of polygon vertices
        
        Args:
            vertices: List of (longitude, latitude) tuples
            project_name: Name for the shapefile
        
        Returns:
            Dict with file path and geometry info
        """
        try:
            ShapefileManager.ensure_shapefile_dir()
            
            if len(vertices) < 3:
                return {
                    'success': False,
                    'error': 'At least 3 vertices required for a polygon'
                }
            
            # Create polygon
            polygon = Polygon(vertices)
            
            if not polygon.is_valid:
                polygon = polygon.buffer(0)  # Fix self-intersecting polygons
            
            # Create GeoDataFrame
            gdf = gpd.GeoDataFrame(
                {'name': [project_name]},
                geometry=[polygon],
                crs='EPSG:4326'
            )
            
            # Save shapefile
            file_path = os.path.join(SHAPEFILE_DIR, f'{project_name}.shp')
            gdf.to_file(file_path)
            
            # Calculate area
            gdf_projected = gdf.to_crs('EPSG:3857')
            area_sqm = gdf_projected.geometry.area.sum()
            area_hectares = area_sqm / 10000
            
            bounds = polygon.bounds
            coords = list(polygon.exterior.coords)
            
            return {
                'success': True,
                'shapefile_path': file_path,
                'area_hectares': float(area_hectares),
                'bounds': {
                    'minx': float(bounds[0]),
                    'miny': float(bounds[1]),
                    'maxx': float(bounds[2]),
                    'maxy': float(bounds[3]),
                    'coordinates': [[float(c[0]), float(c[1])] for c in coords]
                }
            }
        
        except Exception as e:
            logger.error(f"Error creating shapefile from polygon: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def get_geometry_from_bounds(bounds: Dict) -> Dict[str, Any]:
        """
        Convert bounds to geometry format suitable for GEE
        
        Args:
            bounds: Dict with coordinates or minx/miny/maxx/maxy
        
        Returns:
            Dict with geometry in GEE format
        """
        try:
            if 'coordinates' in bounds:
                coords = bounds['coordinates']
            else:
                # Create from bounding box
                minx = bounds.get('minx')
                miny = bounds.get('miny')
                maxx = bounds.get('maxx')
                maxy = bounds.get('maxy')
                
                coords = [
                    [minx, miny],
                    [maxx, miny],
                    [maxx, maxy],
                    [minx, maxy],
                    [minx, miny]
                ]
            
            return {
                'coordinates': coords,
                'type': 'Polygon'
            }
        
        except Exception as e:
            logger.error(f"Error converting bounds to geometry: {e}")
            return {'error': str(e)}
    
    @staticmethod
    def list_available_shapefiles() -> List[Dict[str, Any]]:
        """
        List all available shapefiles in the media directory
        
        Returns:
            List of shapefile information dicts
        """
        try:
            ShapefileManager.ensure_shapefile_dir()
            shapefiles = []
            
            for file in Path(SHAPEFILE_DIR).glob('*.shp'):
                try:
                    gdf = gpd.read_file(str(file))
                    bounds = gdf.total_bounds
                    
                    gdf_projected = gdf.to_crs('EPSG:3857')
                    area_sqm = gdf_projected.geometry.area.sum()
                    area_hectares = area_sqm / 10000
                    
                    shapefiles.append({
                        'name': file.stem,
                        'path': str(file),
                        'area_hectares': float(area_hectares),
                        'feature_count': len(gdf),
                        'bounds': {
                            'minx': float(bounds[0]),
                            'miny': float(bounds[1]),
                            'maxx': float(bounds[2]),
                            'maxy': float(bounds[3])
                        }
                    })
                except Exception as e:
                    logger.warning(f"Error reading shapefile {file}: {e}")
            
            return shapefiles
        
        except Exception as e:
            logger.error(f"Error listing shapefiles: {e}")
            return []
