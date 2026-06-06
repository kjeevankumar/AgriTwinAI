import streamlit as st
import os
from datetime import datetime
from components.weather_module import render_weather_card, get_weather_icon
from components.disease_module import render_disease_card
from components.irrigation_module import render_irrigation_card
from components.fertilizer_module import render_fertilizer_card
from components.satellite_module import render_satellite_card
from components.yield_prediction import render_yield_card
from services.voice_service import VoiceService
from services.db_service import get_latest_analysis, save_recommendations
from utils.language_manager import t, render_html

def calculate_farm_health_score(disease_risk, soil_moisture, rain_probability):
    """Dynamically computes the Farm Health Score (0-100) based on telemetry."""
    score = 100
    
    # Disease impact
    score -= (disease_risk * 0.4)
    
    # Soil moisture deviance (ideal around 75%)
    moisture_dev = abs(75 - soil_moisture)
    score -= (moisture_dev * 0.2)
    
    # Weather risk
    if rain_probability > 80:
        score -= 8
        
    return int(max(min(score, 100), 0))

import base64

def render_uploaded_images_gallery(farm_id):
    """Renders a gallery card of the latest uploaded leaf images batch to fill empty layout space."""
    from services.db_service import get_latest_batch_analyses
    batch = get_latest_batch_analyses(farm_id)
    if not batch:
        return
        
    images_html = ""
    for idx, r in enumerate(batch):
        img_path = r.get("image_path")
        if img_path and os.path.exists(img_path):
            try:
                with open(img_path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode('utf-8')
                images_html += f"""
                <div style="flex: 1; min-width: 90px; max-width: 140px; text-align: center; border: 1px solid #ECEEEF; border-radius: 8px; padding: 6px; background-color: #F9FBF9;">
                    <img src="data:image/png;base64,{b64}" style="width: 100%; border-radius: 6px; aspect-ratio: 1/1; object-fit: cover; margin-bottom: 4px;"/>
                    <span style="font-size: 10.5px; color: #6C7A81; font-weight: 600;">Leaf #{idx+1}</span>
                </div>
                """
            except Exception:
                pass
                
    if not images_html:
        return
        
    render_html(f"""
    <div class="grid-card" style="margin-top: 15px;">
        <div class="grid-card-header">
            <span>📷 {t('uploaded_leaves_gallery')}</span>
        </div>
        <div style="font-size: 11px; color: #6C7A81; margin-bottom: 12px; font-weight: 500;">
            Leaf images analyzed in the latest diagnostic run:
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap;">
            {images_html}
        </div>
    </div>
    """)

def render_dashboard(farm_data, crop_data):
    """Renders the comprehensive AgriTwin Digital Twin Dashboard grid."""
    
    if not farm_data or not crop_data:
        st.warning(t("no_crop_data"))
        return
        
    farmer_name = farm_data.get("farmer_name", "Ramesh")
    location = farm_data.get("location", "Guntur")
    crop_type = crop_data.get("crop_type", "Rice")
    crop_age = crop_data.get("crop_age", 30)
    land_area = farm_data.get("land_area", 2.0)
    
    # 1. Fetch latest disease analysis (prefer session state if fresh, fallback to DB)
    latest_analysis = None
    if "latest_analysis_result" in st.session_state and st.session_state.latest_analysis_result:
        res = st.session_state.latest_analysis_result
        latest_analysis = {
            "disease_name_en": res["disease_name_en"],
            "disease_name_te": res["disease_name_te"],
            "severity": res["severity"],
            "severity_pct": res["severity_pct"],
            "leaf_damage_pct": res["leaf_damage_pct"],
            "discoloration_pct": res["discoloration_pct"],
            "nutrient_deficiency": res["nutrient_deficiency"],
            "water_stress": res["water_stress"],
            "confidence": res["confidence"],
            "suggested_treatment_en": res.get("treatment_en", ""),
            "suggested_treatment_te": res.get("treatment_te", ""),
            "image_path": res.get("image_path")
        }
    else:
        latest_analysis = get_latest_analysis(farm_data["id"])
    
    # 2. Get Weather info
    from services.weather_service import get_weather_data
    weather = get_weather_data(location)
    
    # 3. Construct farm_context with latest_analysis dict included
    farm_context = {
        "farm_id": farm_data["id"],
        "farmer_name": farmer_name,
        "location": location,
        "soil_type": farm_data.get("soil_type", "Clay Black Soil"),
        "land_area": land_area,
        "crop_type": crop_type,
        "crop_age": crop_age,
        "growth_stage": crop_data.get("growth_stage", "Vegetative"),
        "disease_name": latest_analysis["disease_name_en"] if latest_analysis else "None",
        "latest_analysis_dict": latest_analysis
    }
    
    # 4. Get Satellite metrics (simulated telemetry)
    from services.satellite_service import SatelliteService
    satellite = SatelliteService.get_satellite_insights(location, crop_type, crop_age)
    
    # 5. Calculate all metrics dynamically using our Prediction Pipeline
    from services.prediction_pipeline import PredictionPipeline
    metrics = PredictionPipeline.calculate_metrics(farm_context, weather)
    
    health_score = metrics["farm_health_score"]
    disease_risk = metrics["disease_risk"]
    soil_moisture = 100 - metrics["water_stress_percent"] # soil moisture is inverse of water stress
    weather_risk = metrics["weather_risk_percent"]
    nutrient_status = metrics["nutrient_status_percent"]
    
    # Cache the dynamic recommendations in session state so irrigation/fertilizer cards consume them
    cache_key = f"rec_{farm_data['id']}_{weather.get('rain_probability', 70)}"
    if "recommendations_cache" not in st.session_state:
        st.session_state.recommendations_cache = {}
        
    irr_advice_en = "Do Not Irrigate Today" if metrics["water_stress_percent"] < 25 or weather.get("rain_probability", 70) > 60 else "Irrigate Today"
    irr_advice_te = "ఈ రోజు నీరు పెట్టాల్సిన అవసరం లేదు" if metrics["water_stress_percent"] < 25 or weather.get("rain_probability", 70) > 60 else "ఈ రోజు నీరు పెట్టాలి"
    if metrics["water_stress_percent"] > 60:
        irr_advice_en = "Irrigate Immediately"
        irr_advice_te = "వెంటనే నీరు పెట్టాలి"
        
    st.session_state.recommendations_cache[cache_key] = {
        "irrigation": {
            "advice_en": irr_advice_en,
            "advice_te": irr_advice_te,
            "reason_en": f"Soil water stress level is calculated at {metrics['water_stress_percent']}% based on weather and leaf symptoms.",
            "reason_te": f"వాతావరణం మరియు ఆకు లక్షణాల ఆధారంగా నేల నీటి ఒత్తిడి స్థాయి {metrics['water_stress_percent']}% గా లెక్కించబడింది.",
            "water_saving_liters": int(metrics["water_stress_percent"] * 18 * land_area),
            "water_required_liters": int((100 - metrics["water_stress_percent"]) * 18 * land_area)
        },
        "fertilizer": {
            "fertilizer_en": metrics["fertilizer"]["type_en"],
            "fertilizer_te": metrics["fertilizer"]["type_te"],
            "quantity_en": metrics["fertilizer"]["qty_en"],
            "quantity_te": metrics["fertilizer"]["qty_te"],
            "timing_en": metrics["fertilizer"]["timing_en"],
            "timing_te": metrics["fertilizer"]["timing_te"],
            "note_en": metrics["fertilizer"]["warning_en"],
            "note_te": metrics["fertilizer"]["warning_te"]
        }
    }
    
    # Save recommendations automatically
    irr_rec = st.session_state.recommendations_cache[cache_key]["irrigation"]
    fer_rec = st.session_state.recommendations_cache[cache_key]["fertilizer"]
    
    save_recommendations(
        farm_id=farm_data["id"],
        irrigation_advice_en=irr_rec["advice_en"],
        irrigation_advice_te=irr_rec["advice_te"],
        fertilizer_advice_en=fer_rec["fertilizer_en"],
        fertilizer_advice_te=fer_rec["fertilizer_te"],
        weather_advice_en=irr_rec["reason_en"],
        weather_advice_te=irr_rec["reason_te"]
    )
    
    # --- UI LAYOUT ---
    
    # Top Welcome Panel
    welcome_msg = f"స్వాగతం {farmer_name} గారు! మీ పంట ఆరోగ్య నివేదిక" if st.session_state.language == "te" else f"Welcome {farmer_name} garu! Your crop health report"
    date_str = datetime.now().strftime("%d %b %Y | %I:%M %p")
    if st.session_state.language == "te":
        date_str = f"నేడు, {datetime.now().strftime('%d')} మే {datetime.now().strftime('%Y')} | {datetime.now().strftime('%H:%M')}"
    
    render_html(f"""
    <div class="welcome-banner">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div style="font-size: 24px; color: #086F38;">🏡</div>
            <div>
                <b style="font-size: 16px; color: #0F2D1D;">{welcome_msg}</b><br/>
                <span style="font-size: 11px; color: #6C7A81;">{date_str}</span>
            </div>
        </div>
        <div style="display: flex; gap: 20px; align-items: center;">
            <div style="text-align: right;">
                <span style="font-size: 14px; font-weight: 700; color: #1F2E2B;">{weather['current_temp']}°C</span><br/>
                <span style="font-size: 11px; color: #6C7A81;">{weather['condition']}</span>
            </div>
            <div style="border-left: 1px solid #C5CFCD; padding-left: 15px;">
                <span style="font-size: 11px; color: #6C7A81; font-weight: 600;">Rain Probability</span><br/>
                <span style="font-size: 14px; font-weight: 700; color: #0D5C34;">{weather['rain_probability']}%</span>
            </div>
        </div>
    </div>
    """)
    
    # Core KPI Metrics Row
    kpi_cols = st.columns(5)
    
    # 1. Farm Health Score
    with kpi_cols[0]:
        health_cat = t("good_condition") if health_score > 70 else (t("moderate") if health_score > 40 else t("poor"))
        render_html(f"""
        <div class="metric-card-custom">
            <div class="circular-score-ring">
                <div style="text-align: center; line-height: 1.1;">
                    <span style="font-size: 15px; font-weight: 700; color: #166534;">{health_score}</span><br/>
                    <span style="font-size: 8px; color: #6C7A81;">/100</span>
                </div>
            </div>
            <div class="kpi-texts">
                <div class="kpi-header">{t('farm_health_score')}</div>
                <div class="kpi-row">
                    <span class="kpi-status status-green">{health_cat}</span>
                </div>
            </div>
        </div>
        """)
        
    # 2. Disease Risk
    with kpi_cols[1]:
        dis_cat = t("moderate") if disease_risk < 50 else t("high")
        render_html(f"""
        <div class="metric-card-custom">
            <div class="kpi-circle-icon bg-red-light">🦠</div>
            <div class="kpi-texts">
                <div class="kpi-header">{t('disease_risk')}</div>
                <div class="kpi-row">
                    <span class="kpi-status status-orange">{dis_cat}</span>
                    <span class="kpi-val">{disease_risk}%</span>
                </div>
            </div>
        </div>
        """)
        
    # 3. Water Status
    with kpi_cols[2]:
        water_cat = t("good") if soil_moisture > 60 else t("moderate")
        render_html(f"""
        <div class="metric-card-custom">
            <div class="kpi-circle-icon bg-blue-light">💧</div>
            <div class="kpi-texts">
                <div class="kpi-header">{t('water_status')}</div>
                <div class="kpi-row">
                    <span class="kpi-status status-blue">{water_cat}</span>
                    <span class="kpi-val">{soil_moisture}%</span>
                </div>
            </div>
        </div>
        """)
        
    # 4. Nutrient Status
    with kpi_cols[3]:
        nut_cat = t("moderate") if nutrient_status < 70 else t("good")
        render_html(f"""
        <div class="metric-card-custom">
            <div class="kpi-circle-icon bg-green-light">🌿</div>
            <div class="kpi-texts">
                <div class="kpi-header">{t('nutrient_status')}</div>
                <div class="kpi-row">
                    <span class="kpi-status status-green" style="color: #854D0E;">{nut_cat}</span>
                    <span class="kpi-val">{nutrient_status}%</span>
                </div>
            </div>
        </div>
        """)
        
    # 5. Weather Risk
    with kpi_cols[4]:
        w_risk_cat = t("high") if weather_risk > 60 else t("moderate")
        render_html(f"""
        <div class="metric-card-custom">
            <div class="kpi-circle-icon bg-purple-light">⛈️</div>
            <div class="kpi-texts">
                <div class="kpi-header">{t('weather_risk')}</div>
                <div class="kpi-row">
                    <span class="kpi-status status-purple">{w_risk_cat}</span>
                    <span class="kpi-val">{weather_risk}%</span>
                </div>
            </div>
        </div>
        """)

        
    st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)
    
    # Master Grid - Row 1
    row1_cols = st.columns(3)
    
    with row1_cols[0]:
        active_disease = render_disease_card(farm_data["id"], crop_type)
        
    with row1_cols[1]:
        active_irrigation = render_irrigation_card(crop_type, crop_age, land_area, weather, farm_context=farm_context)
        render_uploaded_images_gallery(farm_data["id"])
        
    with row1_cols[2]:
        active_fertilizer = render_fertilizer_card(crop_type, crop_age, farm_context["disease_name"], weather, farm_context=farm_context)
        
    st.markdown("<div style='margin-bottom: 10px;'></div>", unsafe_allow_html=True)
    
    # Master Grid - Row 2
    row2_cols = st.columns(3)
    
    with row2_cols[0]:
        render_weather_card(location)
        
    with row2_cols[1]:
        render_satellite_card(location, crop_type, crop_age)
        
    with row2_cols[2]:
        yield_risk_lbl = metrics["yield_risk_te"] if st.session_state.language == "te" else metrics["yield_risk_en"]
        render_yield_card(crop_type, expected_yield=metrics["expected_yield"], yield_risk_lbl=yield_risk_lbl)
        
    # Bottom Row: AI Farm Advisor horizontal banner
    st.markdown("<div style='margin-bottom: 25px;'></div>", unsafe_allow_html=True)
    
    health_lbl = t("good_condition") if health_score > 70 else (t("moderate") if health_score > 40 else t("poor"))
    fert_name = metrics["fertilizer"]["type_te"] if st.session_state.language == "te" else metrics["fertilizer"]["type_en"]
    fert_qty = metrics["fertilizer"]["qty_te"] if st.session_state.language == "te" else metrics["fertilizer"]["qty_en"]
    fert_timing = metrics["fertilizer"]["timing_te"] if st.session_state.language == "te" else metrics["fertilizer"]["timing_en"]
    fert_warning = metrics["fertilizer"]["warning_te"] if st.session_state.language == "te" else metrics["fertilizer"]["warning_en"]
    
    if st.session_state.language == "te":
        adv_text = f"మీ పంట ఆరోగ్య స్కోరు {health_score}/100 ({health_lbl}). అంచనా దిగుబడి: {metrics['expected_yield']} టన్నులు/హెక్టారు. సిఫార్సు చేసిన ఎరువు: {fert_name} ({fert_qty}). {fert_timing} {fert_warning}"
    else:
        adv_text = f"Your crop has a health score of {health_score}/100 ({health_lbl}). Expected Yield: {metrics['expected_yield']} Tons/Hectare. Recommended Input: {fert_name} ({fert_qty}). {fert_timing} {fert_warning}"
    
    if "latest_advisory_audio_path" not in st.session_state or st.session_state.get("latest_advisory_text") != adv_text:
        audio_path = VoiceService.text_to_speech(adv_text, st.session_state.language)
        st.session_state.latest_advisory_audio_path = audio_path
        st.session_state.latest_advisory_text = adv_text
        
    render_html(f"""
    <div style="background-color: #F0FAF5; border: 1.5px solid #D1EBE0; border-radius: 12px; padding: 15px 20px; display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px;">
        <div style="display: flex; align-items: center; gap: 15px; flex-grow: 1; padding-right: 15px;">
            <span style="font-size: 28px;">🌿</span>
            <div>
                <b style="font-size: 13.5px; color: #086F38;">{t('ai_advisor')}</b><br/>
                <p style="font-size: 13px; color: #2F3E3B; margin: 4px 0 0 0;">{adv_text}</p>
            </div>
        </div>
    </div>
    """)
    
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.session_state.get("latest_advisory_audio_path") and os.path.exists(st.session_state.latest_advisory_audio_path):
            st.audio(st.session_state.latest_advisory_audio_path, format="audio/mp3")
            
    return health_score
