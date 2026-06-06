import streamlit as st
from utils.language_manager import t, render_html

def get_irrigation_recommendation(crop_type, crop_age_days, land_area, weather_data, growth_stage="Vegetative"):
    """
    Computes irrigation suggestions using business rules:
    - High rain probability (>60%): Delay irrigation, save standard water volume.
    - Moderate rain probability (30%-60%): Reduce quantity or adjust based on growth stage.
    - Low rain probability (<30%): Irrigate normally based on growth stage requirements.
    """
    rain_prob = weather_data.get("rain_probability", 70)
    
    # Calculate water volumes based on typical crop requirements and growth stage
    g_stage = (growth_stage or "Vegetative").lower()
    if "flower" in g_stage:
        standard_water = 2200 * land_area
    elif "seed" in g_stage:
        standard_water = 1000 * land_area
    elif "matur" in g_stage or "harvest" in g_stage:
        standard_water = 800 * land_area
    else: # Vegetative
        standard_water = 1700 * land_area
        
    if rain_prob > 60:
        advice_en = "Do Not Irrigate Today"
        advice_te = "ఈ రోజు నీరు పెట్టాల్సిన అవసరం లేదు"
        reason_en = f"Heavy rainfall expected tomorrow ({rain_prob}%). Delay irrigation to prevent waterlogging."
        reason_te = f"రేపు భారీ వర్షం వచ్చే అవకాశం ఉంది ({rain_prob}%). పొలంలో నీరు నిల్వ ఉండకుండా నీటిపారుదలను వాయిదా వేయండి."
        water_saving = standard_water
        irrigate_required = False
    elif rain_prob >= 30:
        if "flower" in g_stage:
            advice_en = "Irrigate Lightly (Flowering)"
            advice_te = "తేలికగా నీరు పెట్టండి (పూత దశ)"
            reason_en = "Flowering stage is highly sensitive to water stress. Irrigate lightly despite rain forecast."
            reason_te = "పూత దశ నీటి కొరతకు చాలా సున్నితమైనది. తేలికపాటి వర్షం సూచన ఉన్నప్పటికీ తేలికగా నీరు పెట్టండి."
            water_saving = standard_water * 0.25
            irrigate_required = True
        elif "matur" in g_stage:
            advice_en = "Drain Field / Do Not Irrigate"
            advice_te = "నీరు పెట్టకండి / డ్రైనేజీ చేయండి"
            reason_en = "Crop is in maturity stage. Excess moisture harms quality. Do not irrigate."
            reason_te = "పంట పక్వ దశలో ఉంది. ఎక్కువ తేమ నాణ్యతను దెబ్బతీస్తుంది. నీరు పెట్టకండి."
            water_saving = standard_water
            irrigate_required = False
        else:
            advice_en = "Reduce Water Quantity"
            advice_te = "నీటి పరిమాణాన్ని తగ్గించండి"
            reason_en = f"Light rain expected ({rain_prob}%). Reduce irrigation volume by 50% to save water."
            reason_te = f"తేలికపాటి వర్షం కురిసే అవకాశం ఉంది ({rain_prob}%). నీటిని ఆదా చేయడానికి నీటి పరిమాణాన్ని 50% తగ్గించండి."
            water_saving = standard_water * 0.5
            irrigate_required = True
    else:
        if "matur" in g_stage:
            advice_en = "Irrigate Minimally"
            advice_te = "చాలా తక్కువగా నీరు పెట్టండి"
            reason_en = "Dry weather, but crop is in maturity stage. Keep soil slightly damp but not wet."
            reason_te = "పొడి వాతావరణం, కానీ పంట పక్వ దశలో ఉంది. నేల కొద్దిగా తేమగా ఉంచండి, తడిగా కాదు."
            water_saving = standard_water * 0.5
            irrigate_required = True
        else:
            advice_en = "Irrigate Today"
            advice_te = "ఈ రోజు నీరు పెట్టాలి"
            reason_en = "Dry and sunny weather. Maintain optimal soil moisture for active growth."
            reason_te = "పొడి మరియు ఎండ వాతావరణం. చురుకైన పెరుగుదలకు సరైన మట్టి తేమను నిర్వహించండి."
            water_saving = 0
            irrigate_required = True
        
    return {
        "irrigation_required": irrigate_required,
        "advice_en": advice_en,
        "advice_te": advice_te,
        "reason_en": reason_en,
        "reason_te": reason_te,
        "water_saving_liters": int(water_saving),
        "water_required_liters": int(standard_water - water_saving)
    }

def render_irrigation_card(crop_type="Rice", crop_age_days=30, land_area=2.0, weather_data=None, farm_context=None):
    """Renders the irrigation advice card with details matching the mockup visual design."""
    if not weather_data:
        weather_data = {"rain_probability": 70}
        
    # Check if Gemini recommendations are available and active
    gemini_active = False
    rec = None
    
    # Initialize cache in session state
    if "recommendations_cache" not in st.session_state:
        st.session_state.recommendations_cache = {}
        
    if farm_context:
        # Import the service function
        from services.gemini_service import get_gemini_recommendations, model_chat
        
        if model_chat is not None:
            # Compute a unique cache key based on farm ID, location, and weather rain probability
            cache_key = f"rec_{farm_context.get('farm_id')}_{weather_data.get('rain_probability', 70)}"
            
            if cache_key in st.session_state.recommendations_cache:
                # Use cached recommendations
                rec_block = st.session_state.recommendations_cache[cache_key]
                if rec_block and "irrigation" in rec_block:
                    rec = rec_block["irrigation"]
                    gemini_active = True
            else:
                # Query Gemini live
                with st.spinner("Calculating live AI advice..."):
                    rec_block = get_gemini_recommendations(farm_context, weather_data)
                    if rec_block and "irrigation" in rec_block and "fertilizer" in rec_block:
                        st.session_state.recommendations_cache[cache_key] = rec_block
                        rec = rec_block["irrigation"]
                        gemini_active = True

    # Fall back to local rules-based recommendations if Gemini fails or is inactive
    if not gemini_active or not rec:
        g_stage = farm_context.get("growth_stage", "Vegetative") if farm_context else "Vegetative"
        local_rec = get_irrigation_recommendation(crop_type, crop_age_days, land_area, weather_data, g_stage)
        rec = {
            "advice_en": local_rec["advice_en"],
            "advice_te": local_rec["advice_te"],
            "reason_en": local_rec["reason_en"],
            "reason_te": local_rec["reason_te"],
            "water_saving_liters": local_rec["water_saving_liters"],
            "water_required_liters": local_rec["water_required_liters"]
        }
    
    advice_text = rec["advice_te"] if st.session_state.language == "te" else rec["advice_en"]
    reason_text = rec["reason_te"] if st.session_state.language == "te" else rec["reason_en"]
    
    # Format water saving numbers with commas
    water_saving_formatted = f"{rec['water_saving_liters']:,}"
    
    render_html(f"""
    <div class="grid-card">
        <div class="grid-card-header">
            💧 {t('irrigation_recommendation')}
        </div>
        <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 15px;">
            <div style="background-color: #E0F2FE; border-radius: 50%; width: 45px; height: 45px; display: flex; align-items: center; justify-content: center;">
                <span style="font-size: 24px; color: #0284C7;">💧</span>
            </div>
            <div>
                <span style="font-size: 15px; font-weight: 700; color: #0284C7;">{advice_text}</span>
            </div>
        </div>
        
        <div style="font-size: 13px; color: #2F3E3B; margin-bottom: 12px; border-bottom: 1px solid #F0F3F2; padding-bottom: 10px;">
            <b>{t('reason')} (Reason):</b><br/>
            <span style="color: #6C7A81; font-weight: 500;">{reason_text}</span>
        </div>
        
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <span style="font-size: 11px; color: #6C7A81; font-weight: 600;">{t('water_saving')}</span><br/>
                <span style="font-size: 20px; font-weight: 700; color: #0284C7;">{water_saving_formatted} {t('liters')}</span>
            </div>
            <div style="font-size: 32px;">🫱🪵</div>
        </div>
    </div>
    """)
    
    return rec
