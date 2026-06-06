import random

# Future scope: Uncomment and configure this when Google Earth Engine access is active
# import ee
# try:
#     ee.Initialize()
# except Exception as e:
#     print(f"Earth Engine initialization failed: {e}")

class SatelliteService:
    """
    Satellite Intelligence Module
    Retrieves NDVI, Vegetation Health, Soil Moisture, and Surface Temperature.
    Currently runs in Mock mode, but structure is ready for Google Earth Engine.
    """
    
    @staticmethod
    def get_satellite_insights(location="Guntur", crop_type="Rice", crop_age_days=30):
        """
        Returns satellite analytics for a farm location.
        In a real implementation, this query would:
          1. Resolve location to coordinates.
          2. Query Sentinel-2 or Landsat 8/9 imagery in Earth Engine.
          3. Calculate NDVI, NDWI (Soil Moisture), and LST (Surface Temperature).
        """
        
        # Here we simulate high-fidelity data based on crop parameters
        # Rice crops are typically flooded (high moisture, moderate NDVI early, high NDVI mid-stage)
        # Cotton crops have different profiles, etc.
        
        # Base settings
        base_ndvi = 0.50
        base_health = 65
        base_moisture = 50
        base_temp = 30.0
        
        if crop_type.lower() in ["rice", "వరి"]:
            # Paddy has high moisture
            base_moisture = 75
            base_temp = 28.0
            # NDVI rises as crop matures
            if crop_age_days < 20:
                base_ndvi = 0.35
                base_health = 70
            elif crop_age_days < 60:
                base_ndvi = 0.72  # Matches design mockup (0.72 NDVI, 78% Veg Health)
                base_health = 78
            else:
                base_ndvi = 0.85
                base_health = 85
        elif crop_type.lower() in ["cotton", "ప్రత్తి"]:
            base_moisture = 55
            base_temp = 32.0
            if crop_age_days < 30:
                base_ndvi = 0.40
                base_health = 68
            else:
                base_ndvi = 0.65
                base_health = 75
        elif crop_type.lower() in ["chilli", "మిరప"]:
            base_moisture = 60
            base_temp = 31.0
            if crop_age_days < 30:
                base_ndvi = 0.45
                base_health = 70
            else:
                base_ndvi = 0.70
                base_health = 80
        else:
            # General crops
            base_moisture = 60
            base_ndvi = 0.60
            base_health = 72
            base_temp = 30.0
            
        # Add small random noise to make the twin feel "alive"
        random.seed(hash(location + crop_type) + crop_age_days)
        ndvi = round(min(max(base_ndvi + random.uniform(-0.03, 0.03), 0.1), 1.0), 2)
        veg_health = int(min(max(base_health + random.randint(-5, 5), 10), 100))
        soil_moisture_val = int(min(max(base_moisture + random.randint(-8, 8), 10), 100))
        surface_temp = round(base_temp + random.uniform(-1.5, 1.5), 1)
        
        # Categorize soil moisture
        if soil_moisture_val < 30:
            moisture_cat_en = "Low"
            moisture_cat_te = "తక్కువ (Low)"
        elif soil_moisture_val < 70:
            moisture_cat_en = "Moderate"
            moisture_cat_te = "మోస్తరు (Moderate)"  # Matches design mockup
        else:
            moisture_cat_en = "High"
            moisture_cat_te = "ఎక్కువ (High)"
            
        return {
            "ndvi": ndvi,
            "veg_health": veg_health,
            "soil_moisture_percent": soil_moisture_val,
            "soil_moisture_category_en": moisture_cat_en,
            "soil_moisture_category_te": moisture_cat_te,
            "surface_temp": surface_temp,
            "environmental_risk_score": 100 - veg_health
        }
