import streamlit as st
import os
from services.gemini_service import get_advisor_response
from services.voice_service import VoiceService
from utils.language_manager import t, render_html

def handle_preset_click(query, farm_context):
    """Callback triggered when a user clicks a preset quick query button."""
    st.session_state.chat_history.append({"role": "user", "content": query})
    
    # Query Gemini AI and get response
    response_text = get_advisor_response(
        query=query, 
        language=st.session_state.language,
        farm_context=farm_context
    )
    
    # Generate Audio read-out
    audio_path = VoiceService.text_to_speech(response_text, st.session_state.language)
    
    # Append bot reply
    st.session_state.chat_history.append({
        "role": "bot",
        "content": response_text,
        "audio_path": audio_path
    })

def handle_custom_submit(farm_context):
    """Callback triggered when the user submits a custom text query in the chat form."""
    query = st.session_state.chat_input_val.strip() if "chat_input_val" in st.session_state else ""
    if query:
        st.session_state.chat_history.append({"role": "user", "content": query})
        
        # Query Gemini AI
        response_text = get_advisor_response(
            query=query, 
            language=st.session_state.language,
            farm_context=farm_context
        )
        
        # Generate Audio
        audio_path = VoiceService.text_to_speech(response_text, st.session_state.language)
        
        # Append bot reply
        st.session_state.chat_history.append({
            "role": "bot",
            "content": response_text,
            "audio_path": audio_path
        })

def render_advisor_chat(farm_context=None):
    """Renders the AI Farm Advisor conversational chatbot page."""
    st.markdown(f"<h3>🤖 {t('ai_advisor')}</h3>", unsafe_allow_html=True)
    st.write("Ask our agricultural expert anything about your farm conditions, diseases, or fertilizer schedules.")
    
    # Initialize message list
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
        
    # Standard quick queries based on language
    quick_queries = [
        ("Should I irrigate today?", "నేడు నీరు పెట్టాలా?"),
        ("What fertilizer should I apply?", "నేను ఏ ఎరువు వేయాలి?"),
        ("Explain leaf disease diagnosis", "ఆకు తెగులు విశ్లేషణను వివరించండి")
    ]
    
    # Display quick option buttons
    st.markdown("<p style='font-size: 13px; font-weight:600; color: #6C7A81; margin-bottom:5px;'>Quick Queries / త్వరిత ప్రశ్నలు:</p>", unsafe_allow_html=True)
    cols = st.columns(3)
    
    for idx, col in enumerate(cols):
        btn_lbl_en, btn_lbl_te = quick_queries[idx]
        btn_lbl = btn_lbl_te if st.session_state.language == "te" else btn_lbl_en
        with col:
            # Handled cleanly via callback to prevent double submissions or stuck states
            st.button(
                btn_lbl, 
                key=f"quick_btn_{idx}", 
                use_container_width=True,
                on_click=handle_preset_click,
                args=(btn_lbl, farm_context)
            )
                
    # Message log rendering
    st.markdown("<div style='margin-top: 15px; border-top: 1px solid #ECEEEF; padding-top: 15px;'></div>", unsafe_allow_html=True)
    
    chat_container = st.container(height=350)
    with chat_container:
        if not st.session_state.chat_history:
            st.markdown(f"<div style='text-align:center; color: #9EADBA; margin-top: 50px;'>No messages yet. Ask a question!</div>", unsafe_allow_html=True)
        else:
            for message in st.session_state.chat_history:
                role = message["role"]
                content = message["content"]
                
                if role == "user":
                    render_html(f"""
                    <div style="display: flex; justify-content: flex-end; margin-bottom: 10px;">
                        <div style="background-color: #E6F4EA; border: 1px solid #D1EBE0; border-radius: 12px; padding: 10px 14px; max-width: 70%; font-size: 13.5px; color: #0C522E;">
                            <b>You:</b><br/>{content}
                        </div>
                    </div>
                    """)
                else:
                    render_html(f"""
                    <div style="display: flex; justify-content: flex-start; margin-bottom: 10px;">
                        <div style="background-color: #F8FAFA; border: 1px solid #E5E9E8; border-radius: 12px; padding: 10px 14px; max-width: 70%; font-size: 13.5px; color: #2F3E3B;">
                            <b>AgriTwin Expert:</b><br/>{content}
                        </div>
                    </div>
                    """)
                    
                    # If this is the latest bot response, show listen button inline
                    if "audio_path" in message and message["audio_path"] and os.path.exists(message["audio_path"]):
                        st.audio(message["audio_path"], format="audio/mp3")
                        
    # Chat Input label above the box for clarity
    st.markdown(f"<p style='font-size:12.5px; color:#2F3E3B; margin-bottom:2px; font-weight:500;'>{t('advisor_placeholder')}</p>", unsafe_allow_html=True)
    
    # Chat Input bar & Form submission to handle enter key and submit button cleanly
    with st.form(key="chat_form", clear_on_submit=True):
        chat_col1, chat_col2, chat_col3 = st.columns([6, 1.2, 1])
        with chat_col1:
            st.text_input(
                label="Chat input", 
                placeholder=t("advisor_placeholder"), 
                key="chat_input_val", 
                label_visibility="collapsed"
            )
        with chat_col2:
            submit_button = st.form_submit_button(t("send"), use_container_width=True)
        with chat_col3:
            voice_button = st.form_submit_button("🎙️", help="Ask with Voice / వాయిస్‌తో అడగండి", use_container_width=True)
            
        if submit_button:
            handle_custom_submit(farm_context)
            st.rerun()
        elif voice_button:
            st.session_state.current_page = "ask_with_voice"
            st.rerun()
            
    if st.session_state.chat_history:
        if st.button("Clear Chat History", key="clear_chat_history_btn"):
            st.session_state.chat_history = []
            st.rerun()

ZOOM_LINK_MOCK = "https://zoom.us/mock"
