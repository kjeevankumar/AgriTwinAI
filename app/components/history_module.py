import streamlit as st
import os
import matplotlib.pyplot as plt
import numpy as np
from services.db_service import get_history_logs, get_all_analyses, get_crops
from services.weather_service import get_weather_data
from services.prediction_pipeline import PredictionPipeline
from utils.language_manager import t, render_html, translate_crop

def generate_trends_plots(analyses, crop_type, weather_data):
    """Generates a high-quality matplotlib figure plotting Disease, Health, and Yield trends."""
    dates = []
    severities = []
    health_scores = []
    yields = []
    
    # Process each upload
    for idx, ans in enumerate(analyses):
        date_str = ans["created_at"].split(" ")[0] # YYYY-MM-DD
        dates.append(f"Upload {idx+1}\n({date_str[-5:]})")
        
        # Calculate parameters for this historical slice
        dummy_context = {
            "crop_type": crop_type,
            "crop_age": 30,
            "growth_stage": "Vegetative",
            "land_area": 2.0,
            "disease_name": ans["disease_name_en"],
            "latest_analysis_dict": ans
        }
        metrics = PredictionPipeline.calculate_metrics(dummy_context, weather_data)
        
        severities.append(ans["severity_pct"])
        health_scores.append(metrics["farm_health_score"])
        yields.append(metrics["expected_yield"])
        
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(5, 7.5), dpi=180)
    x = np.arange(len(dates))
    
    # 1. Disease Severity Trend
    ax1.plot(x, severities, color="#B91C1C", marker="o", linewidth=2, markersize=4)
    ax1.fill_between(x, severities, color="#FEE2E2", alpha=0.3)
    ax1.set_title("Disease Severity Trend (%)", fontsize=8.5, fontweight="bold", color="#991B1B")
    ax1.set_xticks(x)
    ax1.set_xticklabels(dates, fontsize=6)
    ax1.grid(True, linestyle="--", alpha=0.25)
    ax1.set_ylim(0, 100)
    
    # 2. Farm Health Score Trend
    ax2.plot(x, health_scores, color="#086F38", marker="s", linewidth=2, markersize=4)
    ax2.fill_between(x, health_scores, color="#E6F4EA", alpha=0.3)
    ax2.set_title("Farm Health Score Trend", fontsize=8.5, fontweight="bold", color="#065F46")
    ax2.set_xticks(x)
    ax2.set_xticklabels(dates, fontsize=6)
    ax2.grid(True, linestyle="--", alpha=0.25)
    ax2.set_ylim(0, 100)
    
    # 3. Expected Yield Trend
    ax3.plot(x, yields, color="#0284C7", marker="^", linewidth=2, markersize=4)
    ax3.fill_between(x, yields, color="#E0F2FE", alpha=0.3)
    ax3.set_title("Expected Yield (Tons/Hectare)", fontsize=8.5, fontweight="bold", color="#0369A1")
    ax3.set_xticks(x)
    ax3.set_xticklabels(dates, fontsize=6)
    ax3.grid(True, linestyle="--", alpha=0.25)
    
    plt.tight_layout()
    return fig

def render_history_timeline(farm_id):
    """Renders the comprehensive visual timeline history and trend analysis plots."""
    st.markdown(f"<h3>⏳ {t('timeline')}</h3>", unsafe_allow_html=True)
    
    if not farm_id:
        st.warning(t("no_crop_data"))
        return
        
    analyses = get_all_analyses(farm_id)
    history_logs = get_history_logs(farm_id)
    
    # Find crop info
    crops = get_crops(farm_id)
    crop_type = crops[0]["crop_type"] if crops else "Rice"
    weather = get_weather_data("Guntur") # baseline weather
    
    if not analyses:
        st.info("No leaf images uploaded yet. Complete crop leaf uploads under 'Crop Analysis' to visualize history and trend lines.")
        return
        
    col1, col2 = st.columns([1.2, 1])
    
    with col1:
        st.markdown("<p style='font-size:15px; font-weight:700; color:#0E351E; margin-bottom:12px;'>📸 Leaf Upload Timeline</p>", unsafe_allow_html=True)
        
        # Loop backwards to show newest first
        for idx, ans in enumerate(reversed(analyses)):
            original_idx = len(analyses) - idx
            date_str = ans["created_at"]
            dis_en = ans["disease_name_te"] if st.session_state.language == "te" else ans["disease_name_en"]
            sev = ans["severity"]
            sev_pct = ans["severity_pct"]
            damage = ans["leaf_damage_pct"]
            disc = ans["discoloration_pct"]
            deficiency = ans["nutrient_deficiency"]
            
            # Form display block
            img_path = ans["image_path"]
            img_html = ""
            if img_path and os.path.exists(img_path):
                # Using streamlit layout columns to avoid html local path loading block in browser
                pass
                
            card_col1, card_col2 = st.columns([1, 2.5])
            with card_col1:
                if img_path and os.path.exists(img_path):
                    st.image(img_path, width="stretch")
                else:
                    st.markdown("📷 No image")
            with card_col2:
                render_html(f"""
                <div style="font-size: 12px; color: #2F3E3B; line-height: 1.5; margin-bottom: 15px;">
                    <b style="color: #0E351E; font-size:13px;">Upload #{original_idx}: {dis_en}</b><br/>
                    <b>Severity:</b> {sev} ({sev_pct}%) | <b>Leaf Damage:</b> {damage}%<br/>
                    <b>Discoloration:</b> {disc}% | <b>Deficiencies:</b> {deficiency}<br/>
                    <span style="font-size:10px; color:#9EADBA;">Logged: {date_str}</span>
                </div>
                """)
            st.markdown("<hr style='margin: 8px 0; border-color: #ECEEEF;'/>", unsafe_allow_html=True)

    with col2:
        st.markdown("<p style='font-size:15px; font-weight:700; color:#0E351E; margin-bottom:12px;'>📈 Historical Performance Trends</p>", unsafe_allow_html=True)
        if len(analyses) < 2:
            st.warning("Trend charts require at least 2 uploads to draw slopes. Continue uploading images to populate plots.")
        
        fig = generate_trends_plots(analyses, crop_type, weather)
        st.pyplot(fig, clear_figure=True)
        plt.close(fig)
