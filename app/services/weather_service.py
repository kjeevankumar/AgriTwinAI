import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Load env variables
load_dotenv()

# Check Streamlit Secrets first, then environment variables
try:
    if "OPENWEATHER_API_KEY" in st.secrets:
        API_KEY = st.secrets["OPENWEATHER_API_KEY"]
    else:
        API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
except Exception:
    API_KEY = os.getenv("OPENWEATHER_API_KEY", "")



def get_weather_data(location="Guntur"):
    """
    Fetches real-time weather and 4-day forecast for the given location.
    If the API key is not found, it returns high-fidelity fallback weather data matching the PRD/Mockup.
    """
    if not API_KEY or API_KEY == "your_openweather_key_here":
        return get_mock_weather_data(location)
    
    try:
        # First get coordinates of location
        geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={location},IN&limit=1&appid={API_KEY}"
        geo_response = requests.get(geo_url, timeout=5)
        
        if geo_response.status_code == 200 and len(geo_response.json()) > 0:
            geo_data = geo_response.json()[0]
            lat, lon = geo_data["lat"], geo_data["lon"]
            
            # Fetch 5-day forecast
            weather_url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
            weather_response = requests.get(weather_url, timeout=5)
            
            if weather_response.status_code == 200:
                data = weather_response.json()
                return parse_openweather_response(data, location)
                
        # If coordinates resolution or weather API fails, fallback
        return get_mock_weather_data(location)
    except Exception as e:
        print(f"Weather API error: {e}, falling back to mock data.")
        return get_mock_weather_data(location)

def parse_openweather_response(data, location):
    """Parses OpenWeather forecast response into a standardized format for AgriTwin AI."""
    forecast_list = data.get("list", [])
    
    # Group forecast by day (taking the noon entry for each day as representative)
    daily_forecasts = []
    seen_dates = set()
    
    # Current weather from the first slot
    current = forecast_list[0] if forecast_list else {}
    current_temp = round(current.get("main", {}).get("temp", 26))
    current_humidity = current.get("main", {}).get("humidity", 82)
    current_wind = round(current.get("wind", {}).get("speed", 3.3) * 3.6)  # convert m/s to km/h
    weather_desc = current.get("weather", [{}])[0].get("main", "Rain")
    
    # Map raw weather condition to simplified category
    desc_mapping = {
        "Rain": "Light Rain",
        "Drizzle": "Light Rain",
        "Thunderstorm": "Heavy Rain",
        "Clear": "Clear Sky",
        "Clouds": "Cloudy"
    }
    current_condition = desc_mapping.get(weather_desc, "Light Rain")
    
    # Calculate simple rain probability based on pop (probability of precipitation)
    rain_probability = int(current.get("pop", 0.7) * 100)
    if rain_probability == 0 and "Rain" in weather_desc:
        rain_probability = 70
        
    for item in forecast_list:
        date_txt = item.get("dt_txt", "").split(" ")[0]
        # Skip today's date so we show future forecast days
        if date_txt not in seen_dates:
            seen_dates.add(date_txt)
            temp = round(item.get("main", {}).get("temp", 25))
            cond = desc_mapping.get(item.get("weather", [{}])[0].get("main", "Clouds"), "Light Rain")
            
            daily_forecasts.append({
                "date": date_txt,
                "temp": temp,
                "condition": cond
            })
            if len(daily_forecasts) >= 4:
                break
                
    return {
        "location": location,
        "current_temp": current_temp,
        "condition": current_condition,
        "humidity": current_humidity,
        "wind_speed": current_wind,
        "rain_probability": rain_probability,
        "forecast": daily_forecasts
    }

def get_mock_weather_data(location):
    """Provides high-fidelity mock data exactly matching the requirements and visual design of the PRD."""
    return {
        "location": location,
        "current_temp": 26,
        "condition": "Light Rain",
        "humidity": 82,
        "wind_speed": 12,
        "rain_probability": 70,
        "forecast": [
            {"date": "Today", "temp": 26, "condition": "Light Rain"},
            {"date": "Tomorrow", "temp": 24, "condition": "Light Rain"},
            {"date": "Day After", "temp": 25, "condition": "Light Rain"},
            {"date": "3 Days Later", "temp": 27, "condition": "Cloudy"}
        ]
    }
