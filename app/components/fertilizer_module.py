import streamlit as st
from utils.language_manager import t, render_html

def get_fertilizer_recommendation(crop_type, crop_age_days, disease_detected, weather_data, growth_stage="Vegetative"):
    """
    Computes fertilizer advice based on crop type, growth stage, diseases, and weather.
    - Prevents application before heavy rain.
    """
    rain_prob = weather_data.get("rain_probability", 70)
    g_stage = (growth_stage or "Vegetative").lower()
    
    # Choose fertilizer type based on growth stage, crop, and health
    crop_lbl = crop_type.lower()
    
    if "matur" in g_stage or "harvest" in g_stage:
        fertilizer_en = "Not Required"
        fertilizer_te = "ఎరువులు అవసరం లేదు"
        quantity_en = "0 Kg (Maturity Stage)"
        quantity_te = "0 Kg (పంట పక్వ దశ)"
        timing_en = "No application needed"
        timing_te = "ఎరువులు వేయవలసిన అవసరం లేదు"
        note_en = "Crop is ready for harvest. Adding fertilizer now will degrade quality."
        note_te = "పంట కోతకు సిద్ధంగా ఉంది. ఇప్పుడు ఎరువులు వేస్తే నాణ్యత దెబ్బతింటుంది."
        return {
            "fertilizer_en": fertilizer_en,
            "fertilizer_te": fertilizer_te,
            "quantity_en": quantity_en,
            "quantity_te": quantity_te,
            "timing_en": timing_en,
            "timing_te": timing_te,
            "note_en": note_en,
            "note_te": note_te
        }
    elif "flower" in g_stage:
        fertilizer_en = "Potash (MOP) & Boron"
        fertilizer_te = "పొటాష్ (MOP) మరియు బోరాన్"
        quantity_en = "15 Kg/Acre"
        quantity_te = "15 Kg/ఎకరం"
    elif "seed" in g_stage:
        fertilizer_en = "Compost / Organic Starter"
        fertilizer_te = "సేంద్రీయ ఎరువు / కంపోస్ట్"
        quantity_en = "10 Kg/Acre"
        quantity_te = "10 Kg/ఎకరం"
    else: # Vegetative stage
        if "cotton" in crop_lbl:
            fertilizer_en = "NPK (19:19:19)"
            fertilizer_te = "NPK (19:19:19)"
            quantity_en = "25 Kg/Acre"
            quantity_te = "25 Kg/ఎకరం"
        elif disease_detected and "spot" in disease_detected.lower():
            fertilizer_en = "Potash (MOP) & Organic Compost"
            fertilizer_te = "పొటాష్ (MOP) మరియు సేంద్రీయ ఎరువు"
            quantity_en = "15 Kg/Acre"
            quantity_te = "15 Kg/ఎకరం"
        else:
            fertilizer_en = "Urea"
            fertilizer_te = "యూరియా (Urea)"
            quantity_en = "20 Kg/Acre"
            quantity_te = "20 Kg/ఎకరం"
        
    # Apply weather-based warning
    if rain_prob > 60:
        timing_en = "Apply after rainfall"
        timing_te = "వర్షం తర్వాత వేయండి"
        note_en = "Do not apply before rainfall to prevent nutrient runoff"
        note_te = "ఎరువుల కొట్టుకుపోకుండా నిరోధించడానికి వర్షం ముందు వేయకండి"
    else:
        timing_en = "Apply during morning hours"
        timing_te = "ఉదయం పూట వేయండి"
        note_en = "Ensure soil has moderate moisture before applying"
        note_te = "వేసే ముందు నేలలో తగినంత తేమ ఉండేలా చూసుకోండి"
        
    return {
        "fertilizer_en": fertilizer_en,
        "fertilizer_te": fertilizer_te,
        "quantity_en": quantity_en,
        "quantity_te": quantity_te,
        "timing_en": timing_en,
        "timing_te": timing_te,
        "note_en": note_en,
        "note_te": note_te
    }

def render_fertilizer_card(crop_type="Rice", crop_age_days=30, disease_detected=None, weather_data=None, farm_context=None):
    """Renders the fertilizer card matching the mockup visual design."""
    if not weather_data:
        weather_data = {"rain_probability": 70}
        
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
            
            # Since render_irrigation_card runs first on the page, the key is already populated in cache!
            if cache_key in st.session_state.recommendations_cache:
                rec_block = st.session_state.recommendations_cache[cache_key]
                if rec_block and "fertilizer" in rec_block:
                    rec = rec_block["fertilizer"]
                    gemini_active = True
            else:
                # Query Gemini live (if page renders fertilizer first, or irrigation was bypassed)
                with st.spinner("Calculating live AI advice..."):
                    rec_block = get_gemini_recommendations(farm_context, weather_data)
                    if rec_block and "irrigation" in rec_block and "fertilizer" in rec_block:
                        st.session_state.recommendations_cache[cache_key] = rec_block
                        rec = rec_block["fertilizer"]
                        gemini_active = True

    # Fall back to local rules-based recommendations if Gemini fails or is inactive
    if not gemini_active or not rec:
        g_stage = farm_context.get("growth_stage", "Vegetative") if farm_context else "Vegetative"
        local_rec = get_fertilizer_recommendation(crop_type, crop_age_days, disease_detected, weather_data, g_stage)
        rec = {
            "fertilizer_en": local_rec["fertilizer_en"],
            "fertilizer_te": local_rec["fertilizer_te"],
            "quantity_en": local_rec["quantity_en"],
            "quantity_te": local_rec["quantity_te"],
            "timing_en": local_rec["timing_en"],
            "timing_te": local_rec["timing_te"],
            "note_en": local_rec["note_en"],
            "note_te": local_rec["note_te"]
        }
    
    fertilizer_name = rec["fertilizer_te"] if st.session_state.language == "te" else rec["fertilizer_en"]
    quantity_text = rec["quantity_te"] if st.session_state.language == "te" else rec["quantity_en"]
    timing_text = rec["timing_te"] if st.session_state.language == "te" else rec["timing_en"]
    note_text = rec["note_te"] if st.session_state.language == "te" else rec["note_en"]
    
    render_html(f"""
    <div class="grid-card">
        <div class="grid-card-header">
            🌱 {t('fertilizer_recommendation')}
        </div>
        <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 15px;">
            <div style="font-size: 13px; line-height: 1.6; color: #2F3E3B; flex-grow: 1;">
                <b>{t('recommended_fertilizer')}:</b><br/>
                <span style="font-size: 16px; font-weight: 700; color: #15803D;">{fertilizer_name}</span><br/>
                
                <b style="display:inline-block; margin-top: 6px;">{t('quantity')} (Quantity):</b><br/>
                <span style="font-size: 14px; font-weight: 700; color: #1F2E2B;">{quantity_text}</span><br/>
                
                <b style="display:inline-block; margin-top: 6px;">{t('when_to_apply')}:</b><br/>
                <span style="font-size: 14px; font-weight: 700; color: #15803D;">{timing_text}</span><br/>
                
                <b style="display:inline-block; margin-top: 6px; color: #B91C1C;">{t('note')} (Warning):</b><br/>
                <span style="font-size: 13px; font-weight: 500; color: #B91C1C;">{note_text}</span>
            </div>
            
            <div style="background-color: #F0FAF5; border: 1.5px solid #A7F3D0; border-radius: 12px; width: 75px; height: 105px; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 5px; box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);">
                <span style="font-size: 32px;">🫘</span>
                <span style="font-size: 9px; font-weight: 700; color: #065F46; text-align: center; margin-top: 4px;">FERTILIZER</span>
            </div>
        </div>
    </div>
    """)
    
    return rec
