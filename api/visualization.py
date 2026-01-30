"""
Visualization service for satellite analysis data
Generates beautiful, interactive graphs from analysis results
"""

import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import io
import base64
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class VisualizationService:
    """Generate publication-quality visualizations for environmental data"""
    
    @staticmethod
    def create_summary_dashboard(analysis_data):
        """
        Create a comprehensive 4-panel dashboard showing all key metrics
        Returns base64 encoded PNG image
        """
        try:
            fig = plt.figure(figsize=(16, 12))
            fig.suptitle('EcoVision AI - Environmental Analysis Dashboard', 
                        fontsize=20, fontweight='bold', y=0.98)
            
            gs = GridSpec(3, 3, figure=fig, hspace=0.3, wspace=0.3)
            
            # Panel 1: Vegetation Health (NDVI, EVI, Chlorophyll)
            ax1 = fig.add_subplot(gs[0, 0])
            VisualizationService._vegetation_panel(ax1, analysis_data)
            
            # Panel 2: Moisture Levels (NDMI, SAVI)
            ax2 = fig.add_subplot(gs[0, 1])
            VisualizationService._moisture_panel(ax2, analysis_data)
            
            # Panel 3: Environmental Conditions
            ax3 = fig.add_subplot(gs[0, 2])
            VisualizationService._environmental_panel(ax3, analysis_data)
            
            # Panel 4: Composite Health Score
            ax4 = fig.add_subplot(gs[1, :2])
            VisualizationService._health_score_panel(ax4, analysis_data)
            
            # Panel 5: Survival Rate
            ax5 = fig.add_subplot(gs[1, 2])
            VisualizationService._survival_panel(ax5, analysis_data)
            
            # Panel 6: Data Quality
            ax6 = fig.add_subplot(gs[2, :])
            VisualizationService._data_quality_panel(ax6, analysis_data)
            
            # Save to bytes
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
            buf.seek(0)
            image_base64 = base64.b64encode(buf.read()).decode()
            plt.close(fig)
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Error creating dashboard: {e}")
            raise
    
    @staticmethod
    def _vegetation_panel(ax, data):
        """Vegetation health indicators"""
        indices = ['NDVI', 'EVI', 'Chlorophyll']
        values = [
            data.get('ndvi', 0),
            data.get('evi', 0),
            data.get('chlorophyll_index', 0)
        ]
        
        colors = ['#2ecc71', '#27ae60', '#16a085']
        bars = ax.bar(indices, values, color=colors, edgecolor='black', linewidth=2)
        
        # Add value labels
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.3f}',
                   ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        ax.set_ylabel('Index Value', fontweight='bold')
        ax.set_title('🌿 Vegetation Health', fontweight='bold', fontsize=12)
        ax.set_ylim(0, 1)
        ax.grid(axis='y', alpha=0.3)
        ax.set_axisbelow(True)
    
    @staticmethod
    def _moisture_panel(ax, data):
        """Moisture content indicators"""
        indices = ['Plant Water\n(NDMI)', 'Soil Moisture\n(SAVI)']
        values = [
            data.get('plant_water_moisture', 0),
            data.get('soil_moisture_index', 0)
        ]
        
        colors = ['#3498db', '#2980b9']
        bars = ax.bar(indices, values, color=colors, edgecolor='black', linewidth=2)
        
        for bar, val in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.3f}',
                   ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        ax.set_ylabel('Index Value', fontweight='bold')
        ax.set_title('💧 Moisture Levels', fontweight='bold', fontsize=12)
        ax.set_ylim(0, 1)
        ax.grid(axis='y', alpha=0.3)
        ax.set_axisbelow(True)
    
    @staticmethod
    def _environmental_panel(ax, data):
        """Environmental conditions"""
        temp = data.get('ground_temperature', 25)
        rainfall = data.get('rainfall', 100)
        
        # Normalize rainfall to 0-1 scale (assuming max ~300mm)
        rainfall_norm = min(rainfall / 300, 1)
        
        indicators = ['Temperature\n(°C/50)', 'Rainfall\n(mm/300)']
        values = [temp/50, rainfall_norm]
        colors = ['#e74c3c', '#3498db']
        
        bars = ax.bar(indicators, values, color=colors, edgecolor='black', linewidth=2)
        
        ax.text(bars[0].get_x() + bars[0].get_width()/2., bars[0].get_height(),
               f'{temp:.1f}°C',
               ha='center', va='bottom', fontweight='bold', fontsize=10)
        ax.text(bars[1].get_x() + bars[1].get_width()/2., bars[1].get_height(),
               f'{rainfall:.1f}mm',
               ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        ax.set_ylabel('Normalized Value', fontweight='bold')
        ax.set_title('🌍 Environmental', fontweight='bold', fontsize=12)
        ax.set_ylim(0, 1)
        ax.grid(axis='y', alpha=0.3)
        ax.set_axisbelow(True)
    
    @staticmethod
    def _health_score_panel(ax, data):
        """Overall health score gauge"""
        health = data.get('health_score', 0.68)
        crop_green = data.get('crop_greenness', 0.71)
        
        # Create horizontal bar chart showing progression
        metrics = ['Health Score', 'Crop Greenness']
        values = [health, crop_green]
        colors = ['#9b59b6', '#f39c12']
        
        y_pos = np.arange(len(metrics))
        bars = ax.barh(y_pos, values, color=colors, edgecolor='black', linewidth=2)
        
        # Add value labels
        for i, (bar, val) in enumerate(zip(bars, values)):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                   f' {val:.1%}',
                   ha='left', va='center', fontweight='bold', fontsize=11)
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(metrics, fontweight='bold')
        ax.set_xlabel('Score', fontweight='bold')
        ax.set_title('⭐ Overall Health Assessment', fontweight='bold', fontsize=12)
        ax.set_xlim(0, 1)
        ax.grid(axis='x', alpha=0.3)
        ax.set_axisbelow(True)
    
    @staticmethod
    def _survival_panel(ax, data):
        """Tree survival rate gauge"""
        survival = data.get('trees_survival_rate', 0.92)
        
        # Circular gauge
        theta = np.linspace(0, np.pi, 100)
        r = 1
        
        # Background arc
        ax.plot(r * np.cos(theta), r * np.sin(theta), 'k-', linewidth=3)
        
        # Colored segments
        thresholds = [0, 0.33, 0.67, 1.0]
        colors_gauge = ['#e74c3c', '#f39c12', '#2ecc71']
        
        for i in range(len(thresholds)-1):
            theta_seg = np.linspace(np.pi * thresholds[i], np.pi * thresholds[i+1], 50)
            ax.fill_between(r * np.cos(theta_seg), 0, r * np.sin(theta_seg), 
                           color=colors_gauge[i], alpha=0.3)
        
        # Needle
        angle = np.pi * (1 - survival)
        ax.arrow(0, 0, 0.8 * np.cos(angle), 0.8 * np.sin(angle),
                head_width=0.1, head_length=0.1, fc='black', ec='black', linewidth=2)
        
        ax.text(0, -0.3, f'{survival:.1%}', ha='center', fontsize=16, fontweight='bold')
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-0.5, 1.3)
        ax.set_aspect('equal')
        ax.axis('off')
        ax.set_title('🌳 Tree Survival Rate', fontweight='bold', fontsize=12, pad=20)
    
    @staticmethod
    def _data_quality_panel(ax, data):
        """Data quality and source information"""
        ax.axis('off')
        
        # Data source
        data_source = data.get('data_source', 'Unknown')
        is_real = 'Fallback' not in data_source
        
        source_text = "✓ REAL DATA" if is_real else "⚠ FALLBACK DATA"
        source_color = '#2ecc71' if is_real else '#e74c3c'
        
        ax.text(0.05, 0.8, 'Data Quality Report', fontsize=14, fontweight='bold',
               transform=ax.transAxes)
        
        ax.text(0.05, 0.6, f'Data Source: {data_source}', fontsize=11,
               transform=ax.transAxes)
        
        ax.text(0.05, 0.45, f'Status: {source_text}', fontsize=11, fontweight='bold',
               color=source_color, transform=ax.transAxes)
        
        if data.get('sentinel2_images'):
            ax.text(0.05, 0.3, f'Sentinel-2 Images: {data.get("sentinel2_images")}',
                   fontsize=11, transform=ax.transAxes)
        
        analysis_date = data.get('analysis_date', 'Unknown')
        ax.text(0.05, 0.15, f'Analysis Date: {analysis_date}',
               fontsize=10, style='italic', transform=ax.transAxes)
    
    @staticmethod
    def create_index_comparison(analyses_list):
        """
        Create comparison chart across multiple analyses
        analyses_list: list of analysis data dictionaries
        """
        try:
            fig, axes = plt.subplots(2, 2, figsize=(14, 10))
            fig.suptitle('Index Comparison Across Time', fontsize=16, fontweight='bold')
            
            indices_data = {
                'NDVI': [a.get('ndvi', 0) for a in analyses_list],
                'EVI': [a.get('evi', 0) for a in analyses_list],
                'NDMI': [a.get('plant_water_moisture', 0) for a in analyses_list],
                'SAVI': [a.get('soil_moisture_index', 0) for a in analyses_list],
            }
            
            axes_flat = axes.flatten()
            colors_line = ['#2ecc71', '#27ae60', '#3498db', '#f39c12']
            
            for ax, (name, values), color in zip(axes_flat, indices_data.items(), colors_line):
                x = np.arange(len(values))
                ax.plot(x, values, marker='o', linewidth=2.5, markersize=8, 
                       color=color, label=name)
                ax.fill_between(x, values, alpha=0.3, color=color)
                
                ax.set_xlabel('Analysis #', fontweight='bold')
                ax.set_ylabel('Index Value', fontweight='bold')
                ax.set_title(f'{name} Trend', fontweight='bold')
                ax.grid(True, alpha=0.3)
                ax.set_ylim(0, 1)
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
            buf.seek(0)
            image_base64 = base64.b64encode(buf.read()).decode()
            plt.close(fig)
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Error creating comparison chart: {e}")
            raise
    
    @staticmethod
    def create_radar_chart(analysis_data):
        """
        Create radar chart showing all metrics at once
        """
        try:
            fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
            
            categories = ['NDVI', 'EVI', 'Chlorophyll', 'Plant Water', 'Soil Moisture', 
                         'Crop Greenness', 'Health Score', 'Tree Survival']
            values = [
                analysis_data.get('ndvi', 0),
                analysis_data.get('evi', 0),
                analysis_data.get('chlorophyll_index', 0),
                analysis_data.get('plant_water_moisture', 0),
                analysis_data.get('soil_moisture_index', 0),
                analysis_data.get('crop_greenness', 0),
                analysis_data.get('health_score', 0),
                analysis_data.get('trees_survival_rate', 0),
            ]
            
            # Close the plot
            values += values[:1]
            angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
            angles += angles[:1]
            
            ax.plot(angles, values, 'o-', linewidth=2.5, color='#2ecc71', markersize=8)
            ax.fill(angles, values, alpha=0.25, color='#2ecc71')
            ax.set_xticks(angles[:-1])
            ax.set_xticklabels(categories, fontweight='bold')
            ax.set_ylim(0, 1)
            ax.set_title('Environmental Metrics Overview', fontsize=14, fontweight='bold', pad=20)
            ax.grid(True)
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
            buf.seek(0)
            image_base64 = base64.b64encode(buf.read()).decode()
            plt.close(fig)
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Error creating radar chart: {e}")
            raise
