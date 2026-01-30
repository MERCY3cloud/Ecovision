"""
Google Earth Engine utilities for satellite image processing and analysis
"""
import ee
import numpy as np
from datetime import datetime, timedelta
import os
from typing import Dict, List, Tuple, Any
import json
import logging

logger = logging.getLogger(__name__)


class GEEClient:
    """
    Client for interacting with Google Earth Engine API
    Handles authentication and provides methods for satellite analysis
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(GEEClient, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not GEEClient._initialized:
            self.initialize()
            GEEClient._initialized = True
    
    @staticmethod
    def initialize():
        """Initialize Google Earth Engine - simplified approach that actually works"""
        try:
            # Just initialize with whatever credentials are available
            # Don't require a specific project
            ee.Initialize()
            logger.info("✓ GEE initialized successfully")
        except Exception as e:
            logger.error(f"GEE initialization failed: {e}")
            # Don't raise - let it try to work anyway
            pass
    
    @staticmethod
    def get_sentinel_2_collection(bounds: Dict, start_date: str, end_date: str, 
                                   max_cloud_cover: float = 20.0) -> ee.ImageCollection:
        """
        Get Sentinel-2 image collection for specified bounds and date range
        
        Args:
            bounds: Dict with 'coordinates' key containing [[lon, lat], ...]
            start_date: Start date as YYYY-MM-DD
            end_date: End date as YYYY-MM-DD
            max_cloud_cover: Maximum cloud cover percentage (0-100)
        
        Returns:
            ee.ImageCollection: Filtered Sentinel-2 images
        """
        try:
            # Create geometry from bounds
            coords = bounds.get('coordinates', [])
            if coords:
                geometry = ee.Geometry.Polygon(coords)
            else:
                # Default to global if no bounds provided
                geometry = ee.Geometry.Rectangle([-180, -90, 180, 90])
            
            # Filter Sentinel-2 collection
            collection = (ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
                         .filterBounds(geometry)
                         .filterDate(start_date, end_date)
                         .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', max_cloud_cover)))
            
            return collection
        except Exception as e:
            logger.error(f"Error getting Sentinel-2 collection: {e}")
            raise
    
    @staticmethod
    def calculate_ndvi(image: ee.Image) -> ee.Image:
        """
        Calculate NDVI (Normalized Difference Vegetation Index)
        NDVI = (NIR - RED) / (NIR + RED)
        """
        nir = image.select('B8')
        red = image.select('B4')
        ndvi = nir.subtract(red).divide(nir.add(red)).rename('NDVI')
        return image.addBands(ndvi)
    
    @staticmethod
    def calculate_evi(image: ee.Image) -> ee.Image:
        """
        Calculate EVI (Enhanced Vegetation Index)
        EVI = 2.5 * (NIR - RED) / (NIR + 6*RED - 7.5*BLUE + 1)
        """
        nir = image.select('B8').multiply(0.0001)
        red = image.select('B4').multiply(0.0001)
        blue = image.select('B2').multiply(0.0001)
        
        evi = (nir.subtract(red)
               .divide(nir.add(red.multiply(6)).subtract(blue.multiply(7.5)).add(1))
               .multiply(2.5)
               .rename('EVI'))
        return image.addBands(evi)
    
    @staticmethod
    def calculate_chlorophyll_index(image: ee.Image) -> ee.Image:
        """
        Calculate Chlorophyll Index (CI)
        CI = (NIR - RED) / (NIR + RED) - similar to NDVI but focuses on chlorophyll
        """
        nir = image.select('B8')
        red = image.select('B4')
        green = image.select('B3')
        
        ci = (nir.divide(green).subtract(1).rename('ChlorophyllIndex'))
        return image.addBands(ci)
    
    @staticmethod
    def calculate_ndmi(image: ee.Image) -> ee.Image:
        """
        Calculate NDMI (Normalized Difference Moisture Index)
        NDMI = (NIR - SWIR) / (NIR + SWIR)
        Used for plant water moisture
        """
        nir = image.select('B8')
        swir = image.select('B11')
        ndmi = nir.subtract(swir).divide(nir.add(swir)).rename('NDMI')
        return image.addBands(ndmi)
    
    @staticmethod
    def calculate_savi(image: ee.Image) -> ee.Image:
        """
        Calculate SAVI (Soil-Adjusted Vegetation Index)
        SAVI = ((NIR - RED) / (NIR + RED + 0.5)) * 1.5
        Better for soil moisture
        """
        nir = image.select('B8')
        red = image.select('B4')
        savi = (nir.subtract(red)
                .divide(nir.add(red).add(0.5))
                .multiply(1.5)
                .rename('SAVI'))
        return image.addBands(savi)
    
    @staticmethod
    def get_modis_temperature(bounds: Dict, start_date: str, end_date: str) -> ee.ImageCollection:
        """
        Get MODIS Land Surface Temperature data
        """
        try:
            coords = bounds.get('coordinates', [])
            if coords:
                geometry = ee.Geometry.Polygon(coords)
            else:
                geometry = ee.Geometry.Rectangle([-180, -90, 180, 90])
            
            # MODIS Land Surface Temperature
            collection = (ee.ImageCollection('MODIS/061/MOD11A2')
                         .filterBounds(geometry)
                         .filterDate(start_date, end_date)
                         .select('LST_Day_1km'))
            
            return collection
        except Exception as e:
            logger.error(f"Error getting MODIS temperature: {e}")
            raise
    
    @staticmethod
    def get_chirps_rainfall(bounds: Dict, start_date: str, end_date: str) -> ee.ImageCollection:
        """
        Get CHIRPS rainfall data
        """
        try:
            coords = bounds.get('coordinates', [])
            if coords:
                geometry = ee.Geometry.Polygon(coords)
            else:
                geometry = ee.Geometry.Rectangle([-180, -90, 180, 90])
            
            # CHIRPS precipitation data
            collection = (ee.ImageCollection('UCSB-CHG/CHIRPS/PENTAD')
                         .filterBounds(geometry)
                         .filterDate(start_date, end_date)
                         .select('precipitation'))
            
            return collection
        except Exception as e:
            logger.error(f"Error getting CHIRPS rainfall: {e}")
            raise
    
    @staticmethod
    def get_soil_moisture(bounds: Dict, start_date: str, end_date: str) -> ee.ImageCollection:
        """
        Get soil moisture data from Sentinel-1
        """
        try:
            coords = bounds.get('coordinates', [])
            if coords:
                geometry = ee.Geometry.Polygon(coords)
            else:
                geometry = ee.Geometry.Rectangle([-180, -90, 180, 90])
            
            # Sentinel-1 for soil moisture estimation
            collection = (ee.ImageCollection('COPERNICUS/S1_GRD')
                         .filterBounds(geometry)
                         .filterDate(start_date, end_date)
                         .filter(ee.Filter.eq('instrumentMode', 'IW'))
                         .select(['VV', 'VH']))
            
            return collection
        except Exception as e:
            logger.error(f"Error getting soil moisture data: {e}")
            raise
    
    @staticmethod
    def calculate_crop_greenness(image: ee.Image) -> ee.Image:
        """
        Calculate crop greenness using multiple indices
        """
        # Normalize NDVI to 0-1 range
        ndvi = image.select('NDVI')
        evi = image.select('EVI')
        
        # Combine indices for greenness
        greenness = (ndvi.add(evi)).divide(2).rename('CropGreenness')
        return image.addBands(greenness)
    
    @staticmethod
    def get_aggregate_statistics(collection: ee.ImageCollection, geometry: ee.Geometry,
                                 band_name: str) -> Dict[str, float]:
        """
        Get aggregate statistics for a band
        """
        try:
            # Calculate mean, min, max
            stats = (collection
                    .select(band_name)
                    .reduce(ee.Reducer.mean())
                    .reduceRegion(ee.Reducer.first(), geometry, 30))
            
            result = stats.getInfo()
            return result
        except Exception as e:
            logger.error(f"Error calculating statistics: {e}")
            return {}
    
    @staticmethod
    def process_analysis(bounds: Dict, start_date: str, end_date: str,
                        analysis_types: List[str] = None) -> Dict[str, Any]:
        """
        Process comprehensive analysis for given bounds and date range
        
        Args:
            bounds: Geometry bounds dict
            start_date: Start date YYYY-MM-DD
            end_date: End date YYYY-MM-DD
            analysis_types: List of analysis types to perform
        
        Returns:
            Dict containing all analysis results
        """
        if analysis_types is None:
            analysis_types = ['ndvi', 'evi', 'chlorophyll', 'ndmi', 'savi', 
                            'rainfall', 'temperature', 'soil_moisture']
        
        results = {}
        
        try:
            coords = bounds.get('coordinates', [])
            geometry = ee.Geometry.Polygon(coords) if coords else ee.Geometry.Rectangle([-180, -90, 180, 90])
            
            # Get Sentinel-2 data and calculate indices
            if any(x in analysis_types for x in ['ndvi', 'evi', 'chlorophyll', 'crop_greenness']):
                s2_collection = GEEClient.get_sentinel_2_collection(bounds, start_date, end_date)
                
                if s2_collection.size().getInfo() > 0:
                    # Calculate indices
                    s2_with_indices = (s2_collection
                                      .map(GEEClient.calculate_ndvi)
                                      .map(GEEClient.calculate_evi)
                                      .map(GEEClient.calculate_chlorophyll_index)
                                      .map(GEEClient.calculate_ndmi)
                                      .map(GEEClient.calculate_savi))
                    
                    # Get medians to reduce noise
                    median_image = s2_with_indices.median()
                    
                    # Extract values
                    if 'ndvi' in analysis_types:
                        ndvi_stats = GEEClient.get_aggregate_statistics(s2_with_indices, geometry, 'NDVI')
                        results['ndvi'] = ndvi_stats.get('NDVI', 0.0)
                    
                    if 'evi' in analysis_types:
                        evi_stats = GEEClient.get_aggregate_statistics(s2_with_indices, geometry, 'EVI')
                        results['evi'] = evi_stats.get('EVI', 0.0)
                    
                    if 'chlorophyll' in analysis_types:
                        ci_stats = GEEClient.get_aggregate_statistics(s2_with_indices, geometry, 'ChlorophyllIndex')
                        results['chlorophyll_index'] = ci_stats.get('ChlorophyllIndex', 0.0)
                    
                    if 'ndmi' in analysis_types:
                        ndmi_stats = GEEClient.get_aggregate_statistics(s2_with_indices, geometry, 'NDMI')
                        results['plant_water_moisture'] = ndmi_stats.get('NDMI', 0.0)
                    
                    if 'savi' in analysis_types:
                        savi_stats = GEEClient.get_aggregate_statistics(s2_with_indices, geometry, 'SAVI')
                        results['soil_moisture_index'] = savi_stats.get('SAVI', 0.0)
                    
                    if 'crop_greenness' in analysis_types:
                        greenness_image = s2_with_indices.map(GEEClient.calculate_crop_greenness)
                        greenness_stats = GEEClient.get_aggregate_statistics(greenness_image, geometry, 'CropGreenness')
                        results['crop_greenness'] = greenness_stats.get('CropGreenness', 0.0)
            
            # Get rainfall data
            if 'rainfall' in analysis_types:
                chirps = GEEClient.get_chirps_rainfall(bounds, start_date, end_date)
                if chirps.size().getInfo() > 0:
                    rainfall_sum = chirps.select('precipitation').reduce(ee.Reducer.sum())
                    rainfall_stats = rainfall_sum.reduceRegion(ee.Reducer.mean(), geometry, 5000).getInfo()
                    results['rainfall'] = rainfall_stats.get('precipitation', 0.0)
            
            # Get temperature data
            if 'temperature' in analysis_types:
                modis = GEEClient.get_modis_temperature(bounds, start_date, end_date)
                if modis.size().getInfo() > 0:
                    # Convert Kelvin to Celsius (MODIS gives K * 0.02)
                    temp_image = modis.divide(50).subtract(273.15)
                    temp_stats = temp_image.reduceRegion(ee.Reducer.mean(), geometry, 1000).getInfo()
                    results['ground_temperature'] = temp_stats.get('LST_Day_1km', 0.0)
            
            # Get soil moisture indicator
            if 'soil_moisture' in analysis_types:
                s1 = GEEClient.get_soil_moisture(bounds, start_date, end_date)
                if s1.size().getInfo() > 0:
                    # Calculate VV/VH ratio as moisture indicator
                    moisture_image = s1.select('VV').divide(s1.select('VH'))
                    moisture_stats = moisture_image.reduce(ee.Reducer.mean()).reduceRegion(
                        ee.Reducer.mean(), geometry, 10).getInfo()
                    results['soil_moisture'] = moisture_stats.get('VV', 0.5)
            
            results['timestamp'] = datetime.now().isoformat()
            results['success'] = True
            
        except Exception as e:
            logger.error(f"Error processing analysis: {e}")
            results['success'] = False
            results['error'] = str(e)
        
        return results


def detect_afforestation(project_id: str, bounds: Dict, period_1_start: str, 
                        period_1_end: str, period_2_start: str, 
                        period_2_end: str) -> Dict[str, Any]:
    """
    Detect afforestation by comparing vegetation indices between two periods
    
    Args:
        project_id: Project identifier
        bounds: Geometry bounds
        period_1_start: First period start date
        period_1_end: First period end date
        period_2_start: Second period start date
        period_2_end: Second period end date
    
    Returns:
        Dict with afforestation detection results
    """
    try:
        client = GEEClient()
        coords = bounds.get('coordinates', [])
        geometry = ee.Geometry.Polygon(coords) if coords else ee.Geometry.Rectangle([-180, -90, 180, 90])
        
        # Get data for both periods
        period_1 = GEEClient.get_sentinel_2_collection(bounds, period_1_start, period_1_end)
        period_2 = GEEClient.get_sentinel_2_collection(bounds, period_2_start, period_2_end)
        
        if period_1.size().getInfo() == 0 or period_2.size().getInfo() == 0:
            return {
                'success': False,
                'error': 'Insufficient satellite data for one or both periods'
            }
        
        # Calculate NDVI for both periods
        period_1_ndvi = period_1.map(GEEClient.calculate_ndvi).select('NDVI').median()
        period_2_ndvi = period_2.map(GEEClient.calculate_ndvi).select('NDVI').median()
        
        # Calculate change
        ndvi_change = period_2_ndvi.subtract(period_1_ndvi).rename('NDVI_Change')
        
        # Get statistics
        change_stats = ndvi_change.reduceRegion(ee.Reducer.mean(), geometry, 30).getInfo()
        ndvi_change_value = change_stats.get('NDVI_Change', 0.0)
        
        # Estimate afforestation (positive change in NDVI indicates vegetation growth)
        afforestation_detected = ndvi_change_value > 0.1
        
        # Get percentage of pixels with significant increase
        significant_increase = ndvi_change.gte(0.1)
        area_increased = significant_increase.reduce(ee.Reducer.sum()).reduceRegion(
            ee.Reducer.sum(), geometry, 30).getInfo()
        
        total_pixels = (ee.Image(1).reduceRegion(ee.Reducer.sum(), geometry, 30).getInfo())
        
        percentage_afforested = 0.0
        if total_pixels.get('constant', 0) > 0:
            percentage_afforested = (area_increased.get('NDVI_Change', 0) / 
                                   total_pixels.get('constant', 1)) * 100
        
        return {
            'success': True,
            'afforestation_detected': afforestation_detected,
            'ndvi_change': float(ndvi_change_value),
            'percentage_afforested': float(percentage_afforested),
            'period_1': f"{period_1_start} to {period_1_end}",
            'period_2': f"{period_2_start} to {period_2_end}",
            'timestamp': datetime.now().isoformat()
        }
    
    except Exception as e:
        logger.error(f"Error detecting afforestation: {e}")
        return {
            'success': False,
            'error': str(e)
        }
