import streamlit as st
from services.satellite_service import SatelliteService
from utils.language_manager import t, render_html

def render_satellite_card(location="Guntur", crop_type="Rice", crop_age_days=30):
    """Renders the satellite insights card with colored progress indicators."""
    insights = SatelliteService.get_satellite_insights(location, crop_type, crop_age_days)
    
    # Extract values
    ndvi = insights["ndvi"]
    veg_health = insights["veg_health"]
    moisture_lbl = insights["soil_moisture_category_te"] if st.session_state.language == "te" else insights["soil_moisture_category_en"]
    temp = insights["surface_temp"]
    
    # Calculate progress bar percentages
    ndvi_percent = int(ndvi * 100)
    
    render_html(f"""
    <div class="grid-card">
        <div class="grid-card-header">
            🛰️ {t('satellite_insights_title')}
        </div>
        <div style="font-size: 13.5px; line-height: 2.0; color: #2F3E3B;">
            
            <!-- NDVI -->
            <div style="display: flex; justify-content: space-between; margin-bottom: 2px;">
                <span><b>{t('ndvi_score')}</b></span>
                <span style="font-weight: 700; color: #1F2E2B;">{ndvi}</span>
            </div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 8px; width: 100%; margin-bottom: 12px; overflow: hidden;">
                <div style="background-color: #22C55E; height: 100%; width: {ndvi_percent}%;"></div>
            </div>
            
            <!-- Vegetation Health -->
            <div style="display: flex; justify-content: space-between; margin-bottom: 2px;">
                <span><b>{t('vegetation_health')}</b></span>
                <span style="font-weight: 700; color: #1F2E2B;">{veg_health}%</span>
            </div>
            <div style="background-color: #E2E8F0; border-radius: 4px; height: 8px; width: 100%; margin-bottom: 15px; overflow: hidden;">
                <div style="background-color: #22C55E; height: 100%; width: {veg_health}%;"></div>
            </div>
            
            <!-- Soil Moisture & Surface Temp -->
            <div style="display: flex; justify-content: space-between; border-top: 1px solid #F0F3F2; padding-top: 8px; margin-bottom: 6px;">
                <span><b>{t('soil_moisture')}:</b></span>
                <span style="font-weight: 600; color: #D97706;">{moisture_lbl}</span>
            </div>
            <div style="display: flex; justify-content: space-between; border-top: 1px solid #F0F3F2; padding-top: 8px;">
                <span><b>{t('surface_temp')}:</b></span>
                <span style="font-weight: 700; color: #1F2E2B;">{temp}°C</span>
            </div>
        </div>
    </div>
    """)
    
    return insights
