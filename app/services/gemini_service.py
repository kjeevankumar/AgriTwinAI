import os
import json
import streamlit as st
import google.generativeai as genai
from PIL import Image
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



# Configure Gemini
if API_KEY and API_KEY != "your_gemini_key_here":
    genai.configure(api_key=API_KEY)
    # Using gemini-2.5-flash which supports multimodal vision inputs
    model_vision = genai.GenerativeModel('gemini-2.5-flash')
    model_chat = genai.GenerativeModel('gemini-2.5-flash')
else:
    model_vision = None
    model_chat = None
    print("Gemini API key not configured. Running in high-fidelity mock fallback mode.")

def analyze_crop_image(image_file, crop_type="Rice"):
    """
    Analyzes an uploaded leaf image using Gemini Vision to detect crop disease.
    Returns a dictionary with english and telugu parameters.
    """
    if not model_vision:
        return get_mock_disease_analysis(crop_type)
        
    try:
        img = Image.open(image_file)
        
        prompt = f"""
        Analyze this crop leaf image. The farmer indicates the crop type is {crop_type}.
        Determine if there is any crop disease present.
        
        You MUST respond ONLY with a valid JSON block of this structure:
        {{
            "disease_name_en": "Disease Name (English)",
            "disease_name_te": "Disease Name (Telugu)",
            "severity": "Low" or "Moderate" or "High",
            "confidence": 88,
            "treatment_en": "Steps to treat the disease in English.",
            "treatment_te": "Steps to treat the disease in Telugu.",
            "prevention_en": "Prevention methods in English.",
            "prevention_te": "Prevention methods in Telugu."
        }}
        
        Keep your JSON response raw, with no markdown or ```json code blocks.
        If no disease is detected, use "Healthy Leaf" / "ఆరోగ్యకరమైన ఆకు" as the disease name, severity "Low", and provide general plant care advice.
        """
        
        response = model_vision.generate_content([prompt, img])
        response_text = response.text.strip()
        
        # Clean up any potential markdown wrap
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        response_text = response_text.strip()
        
        data = json.loads(response_text)
        return data
    except Exception as e:
        print(f"Gemini Vision API error: {e}. Falling back to mock disease analysis.")
        return get_mock_disease_analysis(crop_type)

def get_advisor_response(query, language="en", farm_context=None):
    """
    Generates a reply from the Gemini Agricultural Expert.
    Tailors the advice using the provided farm context (crop, age, weather, latest disease).
    """
    if not model_chat:
        return get_mock_advisor_response(query, language)
        
    try:
        context_str = ""
        if farm_context:
            context_str = f"""
            Active Farm Context:
            - Farmer: {farm_context.get('farmer_name', 'Ramesh')}
            - Location: {farm_context.get('location', 'Guntur')}
            - Crop Type: {farm_context.get('crop_type', 'Rice')}
            - Crop Age: {farm_context.get('crop_age', 30)} days
            - Crop Growth Stage: {farm_context.get('growth_stage', 'Vegetative')}
            - Soil Type: {farm_context.get('soil_type', 'Clay')}
            - Weather conditions: Temp {farm_context.get('temp', 26)}C, Rain probability {farm_context.get('rain_prob', 70)}%
            - Latest disease analysis: {farm_context.get('disease_name', 'None detected')}
            """
            
        system_instruction = f"""
        You are AgriTwin AI's Virtual Agricultural Expert, a knowledgeable advisor helping farmers maximize their yield.
        Respond to the farmer's query clearly.
        Current Language: {"Telugu" if language == "te" else "English"}.
        You MUST write your response in the requested language. If Telugu is selected, write in native Telugu script.
        Provide actionable, scientific agricultural solutions (what is the problem, why it happens, and what and when to do it).
        {context_str}
        Keep the answer friendly, brief, and under 150 words.
        """
        
        response = model_chat.generate_content(system_instruction + "\nFarmer Query: " + query)
        return response.text.strip()
    except Exception as e:
        print(f"Gemini Chat API error: {e}. Falling back.")
        return get_mock_advisor_response(query, language)

def get_mock_disease_analysis(crop_type="Rice"):
    """Provides high-fidelity mock disease detection based on crop type."""
    crop_lower = crop_type.lower()
    
    if "rice" in crop_lower or "వరి" in crop_lower:
        return {
            "disease_name_en": "Leaf Spot",
            "disease_name_te": "ఆకు మచ్చ (Leaf Spot)", # Matches design mockup
            "severity": "Moderate",
            "confidence": 88,
            "treatment_en": "Apply carbendazim or mancozeb fungicide. Ensure proper spacing to reduce humidity.",
            "treatment_te": "కార్బెండజిమ్ లేదా మాంకోజెబ్ శిలీంద్రనాశకాన్ని పిచికారీ చేయండి. గాలి ప్రసరణ పెంచడానికి తగిన దూరం పాటించండి.",
            "prevention_en": "Use certified disease-free seeds. Clear weeds and keep farm clean.",
            "prevention_te": "ధృవీకరించబడిన వ్యాధి లేని విత్తనాలను ఉపయోగించండి. కలుపు మొక్కలను తొలగించి పొలాన్ని శుభ్రంగా ఉంచండి."
        }
    elif "cotton" in crop_lower or "ప్రత్తి" in crop_lower:
        return {
            "disease_name_en": "Bacterial Blight",
            "disease_name_te": "బాక్టీరియల్ బ్లైట్",
            "severity": "High",
            "confidence": 92,
            "treatment_en": "Spray copper oxychloride combined with streptocycline. Remove infected residues.",
            "treatment_te": "కాపర్ ఆక్సిక్లోరైడ్ మరియు స్ట్రెప్టోసైక్లిన్ మిశ్రమాన్ని పిచికారీ చేయండి. వ్యాధి సోకిన అవశేషాలను నాశనం చేయండి.",
            "prevention_en": "Rotate crops with non-hosts. Grow resistant cotton varieties.",
            "prevention_te": "పంట మార్పిడిని పాటించండి. వ్యాధిని తట్టుకోగల ప్రత్తి రకాలను పండించండి."
        }
    else:
        return {
            "disease_name_en": "Leaf Rust",
            "disease_name_te": "ఆకు తుప్పు తెగులు",
            "severity": "Low",
            "confidence": 85,
            "treatment_en": "Apply sulfur dust or neem oil. Water only the base of plants.",
            "treatment_te": "గంధకపు పొడి లేదా వేప నూనెను వాడండి. నీటిని మొక్కల మొదళ్లలోనే పోయండి.",
            "prevention_en": "Prune lower leaves to improve airflow. Maintain adequate potassium levels.",
            "prevention_te": "గాలి ప్రవాహం కోసం కింది ఆకులను కత్తిరించండి. నేలలో పొటాషియం సమతుల్యతను కాపాడండి."
        }

def get_mock_advisor_response(query, language="en"):
    """Generates localized advisor fallbacks for testing."""
    q = query.lower()
    if language == "te":
        if "నీరు" in q or "నీటిపారుదల" in q or "water" in q or "irrigate" in q:
            return "వర్ష సూచనలు ఉన్నాయి. రేపు భారీ వర్షాలు కురిసే అవకాశం ఉన్నందున, ఈ రోజు మీ పొలానికి నీరు పెట్టకండి. దీనివల్ల నీరు ఆదా అవుతుంది మరియు వేరు కుళ్లు తెగులు రాకుండా ఉంటుంది."
        elif "ఎరువు" in q or "fertilizer" in q or "urea" in q:
            return "వర్షం రాకముందు ఎరువులను వేయకండి, ఎందుకంటే వర్షపు నీటితో అవి కొట్టుకుపోతాయి. వర్షం పడిన తర్వాత తేమ ఉన్నప్పుడు యూరియాను ఎకరానికి 20 కేజీల చొప్పున వేయడం ఎంతో లాభదాయకం."
        elif "ఆకు మచ్చ" in q or "disease" in q or "వ్యాధి" in q:
            return "ఆకు మచ్చ తెగులు తేమ ఎక్కువగా ఉన్నప్పుడు సోకుతుంది. నివారణకు లీటర్ నీటికి 2 గ్రాముల చొప్పున కార్బెండజిమ్ కలిపి పిచికారీ చేయండి. పంట మొదళ్లలో నీరు నిలవకుండా చూసుకోండి."
        else:
            return "నమస్కారం! అగ్రిట్విన్ AI సలహాదారునికి స్వాగతం. మీ పంటలు ఆరోగ్యంగా ఉండటానికి ఎల్లప్పుడూ సరైన సమయంలో నీటిపారుదల మరియు ఎరువులు వేయాలి. మీ పంట రకం ప్రకారం మరింత సమాచారం అందించగలను."
    else:
        # English fallbacks
        if "water" in q or "irrigate" in q:
            return "Rain is forecasted for tomorrow. We advise you to delay irrigation today. This will save water and prevent root diseases due to excessive waterlogging."
        elif "fertilizer" in q or "urea" in q:
            return "Avoid applying fertilizers before heavy rains as nutrients will be washed away. It is recommended to apply 20 Kg of Urea per acre after the rain settles and soil is moist."
        elif "disease" in q or "spot" in q:
            return "Leaf Spot is caused by high humidity. Treat it by spraying Carbendazim fungicide (2g/L). Ensure clean drainage channels to prevent stagnant water."
        else:
            return "Hello! Welcome to AgriTwin AI Advisor. To maximize your yield, ensure timely watering and fertilizer application. Let me know your crop type to give specific recommendations!"

def get_gemini_recommendations(farm_context, weather_data):
    """
    Queries Gemini 2.5 Flash to generate highly customized irrigation and fertilizer recommendations
    based on the farmer's specific profile and weather data.
    """
    if not model_chat:
        return None
        
    try:
        farmer_name = farm_context.get('farmer_name', 'Ramesh')
        location = farm_context.get('location', 'Guntur')
        crop_type = farm_context.get('crop_type', 'Rice')
        crop_age = farm_context.get('crop_age', 30)
        growth_stage = farm_context.get('growth_stage', 'Vegetative')
        soil_type = farm_context.get('soil_type', 'Clay Black Soil')
        land_area = farm_context.get('land_area', 2.0)
        disease_detected = farm_context.get('disease_name', 'None')
        
        # Weather variables
        temp = weather_data.get('current_temp', 26)
        rain_prob = weather_data.get('rain_probability', 70)
        condition = weather_data.get('condition', 'Light Rain')
        
        prompt = f"""
        You are an expert Agricultural Agronomist. Calculate custom irrigation and fertilizer recommendations
        for the following farmer profile:
        - Farmer Name: {farmer_name}
        - Location: {location}
        - Crop Type: {crop_type}
        - Crop Age: {crop_age} days
        - Crop Growth Stage: {growth_stage}
        - Soil Type: {soil_type}
        - Land Area: {land_area} acres
        - Latest Crop Disease Detected: {disease_detected}
        - Current Weather: Temp {temp}C, {condition}, Rain Probability {rain_prob}%

        You MUST respond ONLY with a raw JSON block containing the exact keys and structure:
        {{
            "irrigation": {{
                "irrigation_required": true or false,
                "advice_en": "Short advice in English (e.g., Irrigate Today, Reduce water volume by 50%, Do Not Irrigate Today)",
                "advice_te": "Short advice in Telugu",
                "reason_en": "Scientific reason in English explaining why based on weather, crop age, soil type, and land area",
                "reason_te": "Scientific reason in Telugu",
                "water_saving_liters": 1500,
                "water_required_liters": 3000
            }},
            "fertilizer": {{
                "fertilizer_en": "Specific fertilizer recommendation in English (e.g., Urea, NPK 19-19-19, Potash)",
                "fertilizer_te": "Specific fertilizer recommendation in Telugu",
                "quantity_en": "Quantity recommendation in English (e.g., 20 Kg/Acre, 15 Kg/Acre)",
                "quantity_te": "Quantity recommendation in Telugu",
                "timing_en": "Application timing in English based on weather (e.g., Apply after rain, Apply in morning)",
                "timing_te": "Application timing in Telugu",
                "note_en": "Warning note in English (e.g., Do not apply before rain to prevent runoff)",
                "note_te": "Warning note in Telugu"
            }}
        }}

        Do NOT include any markdown formatting or ```json wrapper. Keep it as raw text.
        """
        
        response = model_chat.generate_content(prompt)
        response_text = response.text.strip()
        
        # Clean up any potential markdown wrap
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
        response_text = response_text.strip()
        
        return json.loads(response_text)
    except Exception as e:
        print(f"Gemini Recommendations API error: {e}")
        return None
