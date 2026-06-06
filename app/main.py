import streamlit as st
import os
import sys

# Add parent directory to path to enable package resolution
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Page Configuration (must be called first)
st.set_page_config(
    page_title="AgriTwin AI",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

from database.connection import init_db
from services.db_service import create_farm, get_farms, add_crop, get_crops, add_history_log
from utils.language_manager import init_language, set_language, t, render_html
from components.dashboard import render_dashboard
from components.disease_module import render_disease_card
from components.irrigation_module import render_irrigation_card
from components.fertilizer_module import render_fertilizer_card
from components.weather_module import render_weather_card
from components.satellite_module import render_satellite_card
from components.yield_prediction import render_yield_card
from components.advisor_module import render_advisor_chat
from components.voice_assistant import render_voice_assistant
from components.history_module import render_history_timeline
from components.reports_module import render_reports_panel

# Load CSS Stylesheet
def load_css():
    css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "styles.css")
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            css_content = f.read()
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
    else:
        st.warning("Styles.css not found.")

import base64

def get_base64_logo():
    logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "logo.png")
    if os.path.exists(logo_path):
        try:
            with open(logo_path, "rb") as f:
                return base64.b64encode(f.read()).decode('utf-8')
        except Exception:
            pass
    return ""

def main():
    # 1. Initialize Database & Languages
    init_db()
    init_language()
    load_css()
    
    # Initialize session states
    if "current_page" not in st.session_state:
        st.session_state.current_page = "dashboard"
        
    # --- HEADER / NAVIGATION BAR ---
    # Render top header bar matching mockup
    header_col1, header_col2, header_col3 = st.columns([2, 1, 1.5])
    
    logo_base64 = get_base64_logo()
    with header_col1:
        if logo_base64:
            logo_html = f'<img src="data:image/png;base64,{logo_base64}" style="width: 45px; height: 45px; object-fit: contain;"/>'
        else:
            logo_html = '<span style="font-size: 32px;">🌿</span>'
            
        render_html(f"""
        <div style="display: flex; align-items: center; gap: 10px;">
            {logo_html}
            <div>
                <span style="font-size: 26px; font-weight: 700; color: #086F38;">{t('app_title')}</span><br/>
                <span style="font-size: 11px; color: #6C7A81; font-weight: 600;">{t('app_tagline')}</span>
            </div>
        </div>
        """)
        
    with header_col2:
        # Language Selector Toggle columns
        lang_col_te, lang_col_en = st.columns(2)
        with lang_col_te:
            if st.button("తెలుగు", key="lang_te_btn", help="తెలుగులోకి మార్చండి"):
                set_language("te")
                st.rerun()
        with lang_col_en:
            if st.button("English", key="lang_en_btn", help="Switch to English"):
                set_language("en")
                st.rerun()
                
        # Inject dynamic CSS to highlight active toggle button based on language state
        if st.session_state.language == "te":
            render_html("""
            <style>
            div[data-testid="column"]:nth-child(2) div[data-testid="column"]:nth-child(1) button {
                background-color: #086F38 !important;
                color: white !important;
                border-color: #086F38 !important;
            }
            div[data-testid="column"]:nth-child(2) div[data-testid="column"]:nth-child(2) button {
                background-color: white !important;
                color: #2F3E3B !important;
                border-color: #C5CFCD !important;
            }
            </style>
            """)
        else:
            render_html("""
            <style>
            div[data-testid="column"]:nth-child(2) div[data-testid="column"]:nth-child(2) button {
                background-color: #086F38 !important;
                color: white !important;
                border-color: #086F38 !important;
            }
            div[data-testid="column"]:nth-child(2) div[data-testid="column"]:nth-child(1) button {
                background-color: white !important;
                color: #2F3E3B !important;
                border-color: #C5CFCD !important;
            }
            </style>
            """)
                
    with header_col3:
        h_col1, h_col2 = st.columns([1, 1.1])
        with h_col1:
            if st.button(f"🎤 {t('voice_assistant')}", key="header_voice_assistant_btn", use_container_width=True):
                st.session_state.current_page = "ask_with_voice"
                st.rerun()
        with h_col2:
            render_html(f"""
            <div style="display: flex; align-items: center; justify-content: flex-end; gap: 8px; border-left: 1px solid #E5E9E8; padding-left: 10px; height: 38px;">
                <div style="background-color: #E2E8F0; width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight:700; color: #2F3E3B;">R</div>
                <div style="text-align: left; line-height: 1.2;">
                    <span style="font-size: 11.5px; font-weight: 700; color: #1F2E2B;">Ramesh</span><br/>
                    <span style="font-size: 9.5px; color: #6C7A81;">{t('farmer')}</span>
                </div>
            </div>
            """)
        
    st.markdown("<hr style='margin-top: 10px; margin-bottom: 20px; border-color: #ECEEEF;'/>", unsafe_allow_html=True)
    
    # --- SIDEBAR ---
    if logo_base64:
        st.sidebar.markdown(f"""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 10px;">
            <img src="data:image/png;base64,{logo_base64}" style="width: 38px; height: 38px; border-radius: 50%; border: 1.5px solid #ffffff; background-color: white; padding: 2px;"/>
            <h2 style="color:#ffffff; margin: 0; font-size: 22px; font-weight: 700;">{t('app_title')}</h2>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.sidebar.markdown(f"<h2 style='color:#ffffff;'>🌱 {t('app_title')}</h2>", unsafe_allow_html=True)
    st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
    
    all_farms = get_farms()
    active_farm = None
    active_crop = None
    
    st.sidebar.markdown(f"<h4 style='color:#ffffff;'>🏡 {t('settings')}</h4>", unsafe_allow_html=True)
    
    if all_farms:
        farm_labels = [f"{f['farmer_name']} ({f['location']}) - ID: {f['id']}" for f in all_farms]
        if "selected_farm_id" not in st.session_state:
            st.session_state.selected_farm_id = all_farms[0]["id"]
            
        farm_ids = [f["id"] for f in all_farms]
        try:
            default_idx = farm_ids.index(st.session_state.selected_farm_id)
        except ValueError:
            default_idx = 0
            
        selected_label = st.sidebar.selectbox(
            "Select Twin Farm / పొలాన్ని ఎంచుకోండి", 
            farm_labels, 
            index=default_idx,
            key="farm_selector_dropdown"
        )
        
        selected_idx = farm_labels.index(selected_label)
        active_farm = all_farms[selected_idx]
        st.session_state.selected_farm_id = active_farm["id"]
        
        crops = get_crops(active_farm["id"])
        if crops:
            active_crop = crops[0]
            
    with st.sidebar.expander("➕ Register New Farm / కొత్త వ్యవసాయం"):
        with st.form(key="farm_details_form"):
            farmer_name = st.text_input(t("farmer_name"), value="Ramesh")
            location = st.text_input(t("location"), value="Guntur")
            # Localized dropdown options dynamically translated based on language setting
            soil_choices = {
                "Clay Black Soil": t("soil_clay_black"),
                "Sandy Loam": t("soil_sandy_loam"),
                "Red Soil": t("soil_red"),
                "Clayey loam": t("soil_clayey_loam")
            }
            crop_choices = {
                "Rice": t("crop_rice"),
                "Cotton": t("crop_cotton"),
                "Chilli": t("crop_chilli"),
                "Maize": t("crop_maize")
            }
            stage_choices = {
                "Seedling": t("stage_seedling"),
                "Vegetative": t("stage_vegetative"),
                "Flowering": t("stage_flowering"),
                "Maturity": t("stage_maturity")
            }

            soil_type = st.selectbox(t("soil_type"), list(soil_choices.values()), index=0)
            land_area = st.number_input(t("land_area"), min_value=0.1, value=2.0, step=0.5)
            
            st.write("---")
            crop_type = st.selectbox(t("crop_type"), list(crop_choices.values()), index=0)
            crop_age = st.number_input(t("crop_age"), min_value=1, value=30)
            growth_stage = st.selectbox(t("growth_stage"), list(stage_choices.values()), index=1) # Default to Vegetative
            
            save_btn = st.form_submit_button(t("save_farm_details"))
            if save_btn:
                # Reverse lookup selected labels to find the clean English keys for database consistency
                db_soil = next((k for k, v in soil_choices.items() if v == soil_type), soil_type)
                db_crop = next((k for k, v in crop_choices.items() if v == crop_type), crop_type)
                db_stage = next((k for k, v in stage_choices.items() if v == growth_stage), growth_stage)
                
                farm_id = create_farm(farmer_name, location, db_soil, land_area)
                add_crop(farm_id, db_crop, crop_age, db_stage)
                
                # Save timeline log
                add_history_log(
                    farm_id=farm_id,
                    event_type="farm_setup",
                    event_details_en="Farm details saved and Digital Twin initialized.",
                    event_details_te="వ్యవసాయ వివరాలు భద్రపరచబడ్డాయి మరియు డిజిటల్ ట్విన్ ప్రారంభించబడింది."
                )
                st.session_state.selected_farm_id = farm_id
                st.success(t("farm_saved_success"))
                st.rerun()

            
    st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
    st.sidebar.markdown("<p style='font-size: 11px; color: #A5D6A7; font-weight: 600; margin-bottom: 8px;'>NAVIGATION MENU</p>", unsafe_allow_html=True)
    
    pages_list = [
        ("dashboard", f"📊 {t('dashboard')}"),
        ("crop_analysis", f"🍃 {t('crop_analysis')}"),
        ("recommendations", f"🛡️ {t('recommendations')}"),
        ("weather", f"🌤️ {t('weather')}"),
        ("satellite_insights", f"🛰️ {t('satellite_insights')}"),
        ("ai_advisor", f"🤖 {t('ai_advisor')}"),
        ("history", f"⏳ {t('history')}"),
        ("reports", f"📄 {t('reports')}")
    ]
    
    for page_id, page_name in pages_list:
        btn_type = "primary" if st.session_state.current_page == page_id else "secondary"
        if st.sidebar.button(page_name, key=f"nav_btn_{page_id}", use_container_width=True, type=btn_type):
            st.session_state.current_page = page_id
            st.rerun()
            
    st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
    if st.sidebar.button(f"🎧 {t('ask_with_voice')}", key="nav_btn_voice", use_container_width=True, type="primary" if st.session_state.current_page == "ask_with_voice" else "secondary"):
        st.session_state.current_page = "ask_with_voice"
        st.rerun()
        
    # --- MAIN CONTENT ROUTER ---
    # Default mock values if no active farm exists to populate the twin on load
    if not active_farm:
        # Create a default profile to make it visual and ready out of the box
        default_farm_id = create_farm("Ramesh", "Guntur", "Clay Black Soil", 2.0)
        add_crop(default_farm_id, "Rice", 30, "Vegetative")
        # Save timeline log
        add_history_log(
            farm_id=default_farm_id,
            event_type="farm_setup",
            event_details_en="Default farm Ramesh Garu loaded.",
            event_details_te="డిఫాల్ట్ వ్యవసాయ ప్రొఫైల్ రమేష్ గారు లోడ్ చేయబడింది."
        )
        st.rerun()
        
    # Fetch latest disease details for context (prefer session state if fresh, fallback to DB)
    latest_analysis = None
    if "latest_analysis_result" in st.session_state and st.session_state.latest_analysis_result:
        latest_analysis = st.session_state.latest_analysis_result
    else:
        from services.db_service import get_latest_analysis
        latest_analysis = get_latest_analysis(active_farm["id"])
        
    latest_disease = latest_analysis["disease_name_en"] if latest_analysis else "None"

    farm_context = {
        "farm_id": active_farm["id"],
        "farmer_name": active_farm["farmer_name"],
        "location": active_farm["location"],
        "soil_type": active_farm["soil_type"],
        "land_area": active_farm["land_area"],
        "crop_type": active_crop["crop_type"],
        "crop_age": active_crop["crop_age"],
        "growth_stage": active_crop["growth_stage"],
        "disease_name": latest_disease
    }
    
    current_page = st.session_state.current_page
    
    if current_page == "dashboard":
        render_dashboard(active_farm, active_crop)
    elif current_page == "crop_analysis":
        render_disease_card(active_farm["id"], active_crop["crop_type"])
    elif current_page == "recommendations":
        st.markdown(f"<h3>🛡️ {t('recommendations')}</h3>", unsafe_allow_html=True)
        
        # Fetch actual weather data for context
        from services.weather_service import get_weather_data
        weather_data = get_weather_data(active_farm["location"])
        
        col1, col2 = st.columns(2)
        with col1:
            render_irrigation_card(
                crop_type=active_crop["crop_type"], 
                crop_age_days=active_crop["crop_age"], 
                land_area=active_farm["land_area"],
                weather_data=weather_data,
                farm_context=farm_context
            )
        with col2:
            render_fertilizer_card(
                crop_type=active_crop["crop_type"], 
                crop_age_days=active_crop["crop_age"],
                disease_detected=latest_disease,
                weather_data=weather_data,
                farm_context=farm_context
            )
    elif current_page == "weather":
        st.markdown(f"<h3>🌤️ {t('weather')}</h3>", unsafe_allow_html=True)
        render_weather_card(active_farm["location"])
    elif current_page == "satellite_insights":
        st.markdown(f"<h3>🛰️ {t('satellite_insights_title')}</h3>", unsafe_allow_html=True)
        render_satellite_card(active_farm["location"], active_crop["crop_type"], active_crop["crop_age"])
        render_yield_card(active_crop["crop_type"])
    elif current_page == "ai_advisor":
        render_advisor_chat(farm_context)
    elif current_page == "history":
        render_history_timeline(active_farm["id"])
    elif current_page == "reports":
        render_reports_panel(active_farm, active_crop, health_score=82)
    elif current_page == "ask_with_voice":
        render_voice_assistant(farm_context)

if __name__ == "__main__":
    main()
