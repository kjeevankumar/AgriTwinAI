import streamlit as st
import os
import sys

# Add parent dir to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from translations import en, te

def init_language():
    """Initializes the language settings in session state."""
    if "language" not in st.session_state:
        st.session_state.language = "en"  # Default is English

def set_language(lang_code):
    """Sets the active language code."""
    st.session_state.language = lang_code

def t(key):
    """Translates a key into the active language, falling back to English or the key name."""
    init_language()
    current_lang = st.session_state.language
    
    if current_lang == "te":
        trans_dict = te.translations
    else:
        trans_dict = en.translations
        
    # Fallback to English dictionary if not found in Telugu
    if key in trans_dict:
        return trans_dict[key]
    elif key in en.translations:
        return en.translations[key]
    
    return key

def render_html(html_code):
    """Cleans HTML string by removing indentation from each line to prevent markdown code block rendering, then renders it."""
    clean_lines = [line.strip() for line in html_code.splitlines() if line.strip()]
    clean_code = "\n".join(clean_lines)
    st.markdown(clean_code, unsafe_allow_html=True)

def translate_crop(crop_name):
    """Translates raw DB crop name into localized display name."""
    mapping = {
        "Rice": t("crop_rice"),
        "Cotton": t("crop_cotton"),
        "Chilli": t("crop_chilli"),
        "Maize": t("crop_maize")
    }
    return mapping.get(crop_name, crop_name)

def translate_soil(soil_name):
    """Translates raw DB soil type into localized display name."""
    mapping = {
        "Clay Black Soil": t("soil_clay_black"),
        "Sandy Loam": t("soil_sandy_loam"),
        "Red Soil": t("soil_red"),
        "Clayey loam": t("soil_clayey_loam")
    }
    return mapping.get(soil_name, soil_name)

def translate_stage(stage_name):
    """Translates raw DB growth stage into localized display name."""
    mapping = {
        "Seedling": t("stage_seedling"),
        "Vegetative": t("stage_vegetative"),
        "Flowering": t("stage_flowering"),
        "Maturity": t("stage_maturity")
    }
    return mapping.get(stage_name, stage_name)


