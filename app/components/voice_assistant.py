import streamlit as st
import os
from services.voice_service import VoiceService
from services.gemini_service import get_advisor_response
from utils.language_manager import t, render_html

def render_voice_assistant(farm_context=None):
    """Renders the voice assistant control interface."""
    st.markdown(f"<h3>🎙️ {t('voice_assistant_mic')}</h3>", unsafe_allow_html=True)
    st.write(t("voice_assistant_mic_prompt"))
    
    # Check if audio_input exists, otherwise fallback to standard file uploader
    audio_file = None
    if hasattr(st, "audio_input"):
        audio_file = st.audio_input("Record your question / మీ ప్రశ్నను రికార్డ్ చేయండి", key="voice_mic")
    else:
        # Fallback file uploader
        audio_file = st.file_uploader("Upload WAV/MP3 recording / రికార్డింగ్‌ను అప్‌లోడ్ చేయండి", type=["wav", "mp3"], key="voice_file")
        
    text_fallback = st.text_input("Or type your query (fallback) / లేదా ఇక్కడ టైప్ చేయండి:", key="voice_text_fallback")
    
    # Process Voice Input
    if st.button(t("send"), key="process_voice_btn", type="primary"):
        query = ""
        if audio_file:
            with st.spinner("Transcribing voice... / వాయిస్‌ని అనువదిస్తోంది..."):
                audio_bytes = audio_file.read()
                query = VoiceService.speech_to_text(audio_bytes, st.session_state.language)
        elif text_fallback:
            query = text_fallback
            
        if query:
            st.markdown(f"**Recognized Query / గుర్తించబడిన ప్రశ్న:** *\"{query}\"*")
            
            with st.spinner("Thinking... / సలహాదారు ఆలోచిస్తున్నారు..."):
                # Query AI Advisor
                response = get_advisor_response(
                    query=query, 
                    language=st.session_state.language,
                    farm_context=farm_context
                )
                
                st.session_state.voice_chat_response = response
                
                # Generate Speech (TTS)
                tts_path = VoiceService.text_to_speech(response, st.session_state.language)
                st.session_state.voice_chat_audio_path = tts_path
                st.rerun()

    # Display Response
    if st.session_state.get("voice_chat_response"):
        render_html(f"""
        <div style="background-color: #F0FAF5; border-left: 5px solid #086F38; border-radius: 8px; padding: 16px; margin-top: 15px;">
            <div style="font-weight: 700; color: #086F38; margin-bottom: 8px;">🌾 AI Advisor Response:</div>
            <p style="font-size: 14px; color: #2F3E3B; margin-bottom: 12px;">{st.session_state.voice_chat_response}</p>
        </div>
        """)
        
        # Audio Playback Widget
        audio_path = st.session_state.get("voice_chat_audio_path")
        if audio_path and os.path.exists(audio_path):
            st.audio(audio_path, format="audio/mp3")
            
            # Button to clear voice chat state
            if st.button("Clear / క్లియర్ చేయండి", key="clear_voice_state"):
                st.session_state.voice_chat_response = None
                st.session_state.voice_chat_audio_path = None
                st.rerun()
