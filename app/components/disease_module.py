import streamlit as st
from PIL import Image
import io
import os
import hashlib
import shutil
from services.image_analysis_service import ImageAnalysisService
from services.db_service import save_analysis, get_latest_analysis, add_history_log
from utils.language_manager import t, render_html

def render_disease_card(farm_id, crop_type="Rice"):
    """
    Renders the crop disease analysis card.
    Supports single or multiple image uploads, aggregates diagnostic metrics,
    and automatically organizes files into training datasets.
    """
    render_html(f"""
    <div class="grid-card">
        <div class="grid-card-header">
            🍃 {t('crop_analysis')}
        </div>
    </div>
    """)
    
    # Image upload widget inside the grid slot supporting multiple file uploads
    uploaded_files = st.file_uploader(
        t("image_uploader_label"), 
        type=["jpg", "jpeg", "png"], 
        accept_multiple_files=True,
        key="disease_uploader"
    )
    
    # Check if there is an existing analysis in session state or DB
    latest_analysis = None
    if farm_id:
        latest_analysis = get_latest_analysis(farm_id)
        
    if uploaded_files:
        # Generate a combined hash representing the batch of files to avoid infinite analysis loops
        batch_sig = b"".join([f.name.encode() + str(f.size).encode() for f in uploaded_files])
        batch_hash = hashlib.md5(batch_sig).hexdigest()
        
        if st.session_state.get("last_analyzed_batch_hash") != batch_sig:
            with st.spinner(f"Analyzing {len(uploaded_files)} leaf image(s) with AI..."):
                results_block = ImageAnalysisService.analyze_batch(uploaded_files, crop_type)
                
                if results_block:
                    individual_results = results_block["individual_results"]
                    aggregated = results_block["aggregated"]
                    
                    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                    uploads_dir = os.path.join(base_dir, "assets", "uploads")
                    os.makedirs(uploads_dir, exist_ok=True)
                    
                    # Ensure training dataset folders exist
                    for folder in ["healthy", "leaf_blight", "rust", "spot", "deficiency"]:
                        os.makedirs(os.path.join(base_dir, "dataset", folder), exist_ok=True)
                        
                    for idx, (f, res) in enumerate(zip(uploaded_files, individual_results)):
                        f.seek(0)
                        file_bytes = f.read()
                        file_hash = hashlib.md5(file_bytes).hexdigest()[:8]
                        
                        img_path = os.path.join(uploads_dir, f"leaf_{farm_id}_{file_hash}_{idx}.png")
                        img = Image.open(io.BytesIO(file_bytes))
                        img.save(img_path)
                        
                        # Save individual image diagnosis to database
                        save_analysis(
                            farm_id=farm_id,
                            image_path=img_path,
                            disease_name_en=res["disease_name_en"],
                            disease_name_te=res["disease_name_te"],
                            severity=res["severity"],
                            confidence=res["confidence"],
                            suggested_treatment_en=res["treatment_en"],
                            suggested_treatment_te=res["treatment_te"],
                            severity_pct=res["severity_pct"],
                            leaf_damage_pct=res["leaf_damage_pct"],
                            discoloration_pct=res["discoloration_pct"],
                            nutrient_deficiency=res["nutrient_deficiency"],
                            water_stress=res["water_stress"]
                        )
                        
                        # Organise into training folders based on class output
                        dest_folder = "healthy"
                        dis_en = res["disease_name_en"].lower()
                        def_en = res["nutrient_deficiency"].lower()
                        
                        if "blight" in dis_en:
                            dest_folder = "leaf_blight"
                        elif "rust" in dis_en:
                            dest_folder = "rust"
                        elif "spot" in dis_en:
                            dest_folder = "spot"
                        elif def_en != "none" and def_en != "":
                            dest_folder = "deficiency"
                            
                        dest_path = os.path.join(base_dir, "dataset", dest_folder, f"leaf_{farm_id}_{file_hash}_{idx}.png")
                        shutil.copy(img_path, dest_path)
                        
                    # Save timeline event log
                    add_history_log(
                        farm_id=farm_id,
                        event_type="disease_detection",
                        event_details_en=f"Uploaded {len(uploaded_files)} images. Aggregated Severity: {aggregated['severity_pct']}%. Most Common: {aggregated['disease_name_en']}.",
                        event_details_te=f"{len(uploaded_files)} చిత్రాలను విశ్లేషించారు. సగటు తీవ్రత: {aggregated['severity_pct']}%. తెగులు: {aggregated['disease_name_te']}."
                    )
                    
                    st.session_state.last_analyzed_batch_hash = batch_sig
                    aggregated["image_path"] = img_path
                    st.session_state.latest_analysis_result = aggregated
                    st.success(t("analysis_complete"))
                    st.rerun()
                    
    # Retrieve current analysis to display
    display_data = st.session_state.get("latest_analysis_result")
    if not display_data and latest_analysis:
        display_data = {
            "disease_name_en": latest_analysis["disease_name_en"],
            "disease_name_te": latest_analysis["disease_name_te"],
            "severity": latest_analysis["severity"],
            "severity_pct": latest_analysis["severity_pct"],
            "leaf_damage_pct": latest_analysis["leaf_damage_pct"],
            "discoloration_pct": latest_analysis["discoloration_pct"],
            "nutrient_deficiency": latest_analysis["nutrient_deficiency"],
            "water_stress": latest_analysis["water_stress"],
            "confidence": latest_analysis["confidence"],
            "treatment_en": latest_analysis["suggested_treatment_en"],
            "treatment_te": latest_analysis["suggested_treatment_te"],
            "image_path": latest_analysis["image_path"]
        }
        
    # Render layout if data is available, otherwise show placeholder
    if display_data:
        col1, col2 = st.columns([1.2, 1.8])
        
        # Display uploaded leaf image (or last image of batch)
        with col1:
            img_path = display_data.get("image_path")
            if img_path and os.path.exists(img_path):
                st.image(img_path, width="stretch")
            else:
                render_html("""
                <div style="background-color:#E8F5E9; border-radius:10px; height:120px; display:flex; align-items:center; justify-content:center; border:1px dashed #A5D6A7;">
                    <span style="font-size:32px;">🍃</span>
                </div>
                """)
                
        # Display analysis metrics
        with col2:
            dis_name = display_data["disease_name_te"] if st.session_state.language == "te" else display_data["disease_name_en"]
            sev_lbl = t("moderate") if display_data["severity"].lower() == "moderate" else (t("high") if display_data["severity"].lower() == "high" else t("low"))
            sev_pct = display_data.get("severity_pct", 0.0)
            
            render_html(f"""
            <div style="font-size: 13px; line-height: 1.7; color: #2F3E3B;">
                <b>{t('disease_name')}:</b><br/>
                <span style="font-size: 15px; font-weight: 700; color: #B91C1C;">{dis_name}</span><br/>
                <b>{t('severity')}:</b><br/>
                <span style="font-weight: 600; color: #D97706;">{sev_lbl} ({sev_pct}%)</span><br/>
                <b>{t('confidence')}:</b><br/>
                <span style="font-weight: 700; color: #059669;">{display_data['confidence']}%</span>
            </div>
            """)
            
            # View details toggle in Streamlit
            if st.button(t("view_details"), key="view_details_btn"):
                st.session_state.show_disease_details = True
                
        # Expanded detail pane
        if st.session_state.get("show_disease_details"):
            treat_text = display_data["treatment_te"] if st.session_state.language == "te" else display_data["treatment_en"]
            render_html(f"""
            <div style="background-color: #FEF2F2; border: 1.5px solid #FCA5A5; border-radius: 8px; padding: 12px; margin-top: 10px; font-size: 13px; color: #7F1D1D;">
                <b>🚨 Recommendations & Symptoms:</b><br/>
                <p><b>Deficiency:</b> {display_data.get('nutrient_deficiency', 'none')}</p>
                <p><b>Water Stress:</b> {display_data.get('water_stress', 'none')}</p>
                <p><b>Leaf Damage:</b> {display_data.get('leaf_damage_pct', 0.0)}% | <b>Discoloration:</b> {display_data.get('discoloration_pct', 0.0)}%</p>
                <hr style="margin: 8px 0; border-color: #FCA5A5;"/>
                <b>Treatment:</b> {treat_text}
            </div>
            """)
            if st.button("Close Details", key="close_details_btn"):
                st.session_state.show_disease_details = False
                st.rerun()
    else:
        st.info(t("upload_leaf_image_warning"))
        
    return display_data
