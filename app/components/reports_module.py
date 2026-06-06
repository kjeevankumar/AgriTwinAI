import streamlit as st
import os
from utils.pdf_generator import generate_pdf_report
from services.db_service import save_report, get_reports, add_history_log, get_latest_analysis, get_latest_recommendations
from services.weather_service import get_weather_data
from utils.language_manager import t, render_html

def render_reports_panel(farm_data, crop_data, health_score):
    """Renders the downloadable reports list and triggers PDF exports."""
    st.markdown(f"<h3>📄 {t('report_download')}</h3>", unsafe_allow_html=True)
    
    if not farm_data:
        st.warning(t("no_crop_data"))
        return
        
    farm_id = farm_data["id"]
    
    latest_analysis = get_latest_analysis(farm_id) or {
        "disease_name_en": "None detected",
        "disease_name_te": "గుర్తించబడలేదు",
        "severity": "Low",
        "confidence": 100.0,
        "suggested_treatment_en": "Plant is in healthy condition. Follow standard schedules.",
        "suggested_treatment_te": "మొక్క ఆరోగ్యకరమైన స్థితిలో ఉంది. సాధారణ పద్ధతులను అనుసరించండి."
    }
    
    latest_recs = get_latest_recommendations(farm_id) or {
        "irrigation_advice_en": "Irrigate normally based on soil checks.",
        "irrigation_advice_te": "నేల తేమ తనిఖీల ఆధారంగా సాధారణంగా నీరు పెట్టండి.",
        "fertilizer_advice_en": "Apply fertilizers as per crop stages.",
        "fertilizer_advice_te": "పంట ఎదుగుదల దశల ప్రకారం ఎరువులు వేయండి."
    }
    
    weather = get_weather_data(farm_data.get("location", "Guntur"))
    
    col1, col2 = st.columns([1.5, 1])
    with col1:
        st.write("Generate a formal agricultural diagnostic report containing crop health analysis, irrigation advice, and weather risk assessments in your active language.")
        
    with col2:
        lang_lbl = "English" if st.session_state.language == "en" else "తెలుగు"
        btn_txt = f"{t('download_pdf')} ({lang_lbl})"
        
        if st.button(btn_txt, key="gen_pdf_btn", type="primary"):
            with st.spinner(t("generating_pdf")):
                pdf_path = generate_pdf_report(
                    farm_data=farm_data,
                    crop_data=crop_data,
                    weather_data=weather,
                    analysis_data=latest_analysis,
                    recommendation_data=latest_recs,
                    health_score=health_score,
                    language=st.session_state.language
                )
                
                # Save to reports list in DB
                report_name = f"AgriTwin_Health_Report_{lang_lbl}"
                save_report(
                    farm_id=farm_id,
                    report_name=report_name,
                    language=st.session_state.language,
                    file_path=pdf_path
                )
                
                # Add timeline history
                add_history_log(
                    farm_id=farm_id,
                    event_type="report_download",
                    event_details_en=f"Generated PDF report in {lang_lbl}.",
                    event_details_te=f"{lang_lbl} లో PDF నివేదికను సృష్టించారు."
                )
                
                st.session_state.latest_pdf_path = pdf_path
                st.success("Report Generated successfully!")
                
    # Show Download Link if ready
    latest_pdf = st.session_state.get("latest_pdf_path")
    if latest_pdf and os.path.exists(latest_pdf):
        with open(latest_pdf, "rb") as f:
            pdf_bytes = f.read()
            
        st.download_button(
            label="⬇️ Click to Download PDF File",
            data=pdf_bytes,
            file_name=os.path.basename(latest_pdf),
            mime="application/pdf",
            key="pdf_downloader"
        )
        st.markdown("<hr/>", unsafe_allow_html=True)
        
    reports = get_reports(farm_id)
    if reports:
        st.markdown("<p style='font-size:14px; font-weight:600; color:#0F2D1D;'>Previous Reports History:</p>", unsafe_allow_html=True)
        for rep in reports:
            rep_lang = "English" if rep["language"] == "en" else "తెలుగు"
            rep_date = rep["created_at"]
            st.markdown(f"📄 **{rep['report_name']}** ({rep_lang}) - *{rep_date}*")
