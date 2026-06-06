import os
import tempfile
import streamlit as st
from gtts import gTTS
import google.generativeai as genai
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Check Streamlit Secrets first, then environment variables
try:
    if "GEMINI_API_KEY" in st.secrets:
        API_KEY = st.secrets["GEMINI_API_KEY"]
    else:
        API_KEY = os.getenv("GEMINI_API_KEY", "")
except Exception:
    API_KEY = os.getenv("GEMINI_API_KEY", "")



class VoiceService:
    """
    Speech-to-Text (Whisper/Gemini Audio) and Text-to-Speech (gTTS) module.
    """
    
    @staticmethod
    def text_to_speech(text, language="en"):
        """
        Converts text to speech using gTTS and returns the path to the temporary audio file.
        Uses language="te" for Telugu and "en" for English.
        """
        try:
            # Clean text a bit
            cleaned_text = text.replace("*", "").replace("#", "").strip()
            
            # Map code for gTTS ('te' or 'en')
            lang_code = "te" if language == "te" else "en"
            
            tts = gTTS(text=cleaned_text, lang=lang_code, slow=False)
            
            # Save to temp file in a persistent assets/temp directory inside the workspace
            temp_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "temp")
            os.makedirs(temp_dir, exist_ok=True)
            
            # Unique temp file
            temp_path = os.path.join(temp_dir, f"speech_{language}_{hash(cleaned_text) & 0xffffffff}.mp3")
            
            # Write only if it doesn't already exist to cache it
            if not os.path.exists(temp_path):
                tts.save(temp_path)
                
            return temp_path
        except Exception as e:
            print(f"Error in Text-to-Speech generation: {e}")
            return None

    @staticmethod
    def speech_to_text(audio_bytes, language="en"):
        """
        Transcribes audio bytes into text.
        Sends audio bytes directly to Gemini 1.5 Flash which has native multilingual speech recognition.
        If Gemini is offline, falls back to mock voice queries.
        """
        if not API_KEY or API_KEY == "your_gemini_key_here":
            return VoiceService.get_mock_transcription(language)
            
        try:
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            # Structure for audio input
            prompt = f"""
            You are a speech transcriber for a farming app.
            Listen to this audio. Transcribe what the farmer is saying exactly.
            The spoken language is expected to be {"Telugu" if language == "te" else "English"}.
            Output ONLY the text transcription. Do not explain or add annotations.
            """
            
            # Prepare audio content dict for API
            audio_data = {
                "mime_type": "audio/wav",  # default recording format
                "data": audio_bytes
            }
            
            # Under new API google-genai or legacy google-generativeai, 
            # we pass inline data as content dict
            response = model.generate_content([prompt, audio_data])
            return response.text.strip()
        except Exception as e:
            print(f"Error in Speech-to-Text transcription: {e}")
            return VoiceService.get_mock_transcription(language)

    @staticmethod
    def get_mock_transcription(language="en"):
        """Returns mock questions based on selected language."""
        if language == "te":
            return "నేడు నీరు పెట్టాలా?" # "Should I irrigate today?" in Telugu
        else:
            return "Should I water my crop today?"
