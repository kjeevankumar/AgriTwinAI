import streamlit as st
from services.weather_service import get_weather_data
from utils.language_manager import t, render_html

def get_weather_icon(condition):
    """Returns an emoji representing the weather condition."""
    cond = condition.lower()
    if "rain" in cond:
        return "🌧️"
    elif "cloud" in cond:
        return "☁️"
    elif "clear" in cond or "sun" in cond:
        return "☀️"
    elif "snow" in cond:
        return "❄️"
    elif "wind" in cond:
        return "💨"
    return "🌤️"

def render_weather_card(location="Guntur"):
    """Renders the weather info card for the dashboard."""
    weather = get_weather_data(location)
    
    # Custom HTML container matching the mockup design
    render_html(f"""
    <div class="grid-card">
        <div class="grid-card-header">
            🌤️ {t('weather_info')}
        </div>
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 15px;">
            <div style="display: flex; align-items: center; gap: 15px;">
                <span style="font-size: 45px;">{get_weather_icon(weather['condition'])}</span>
                <div>
                    <span style="font-size: 32px; font-weight: 700; color: #1F2E2B;">{weather['current_temp']}°C</span><br/>
                    <span style="font-size: 13px; color: #6C7A81; font-weight: 500;">{weather['condition']}</span>
                </div>
            </div>
            <div style="font-size: 13px; color: #2F3E3B; text-align: right; line-height: 1.6;">
                <b>{t('humidity')}:</b> {weather['humidity']}%<br/>
                <b>{t('wind')}:</b> {weather['wind_speed']} km/h<br/>
                <b>{t('rain_probability')}:</b> {weather['rain_probability']}%
            </div>
        </div>
    </div>
    """)
    
    # Render 4-day forecast horizontally using Streamlit columns
    cols = st.columns(4)
    forecast_days = weather["forecast"]
    
    for idx, col in enumerate(cols):
        if idx < len(forecast_days):
            day = forecast_days[idx]
            
            # Map default label date
            day_label = day["date"]
            if idx == 0:
                day_label = t("today")
            elif idx == 1:
                day_label = t("tomorrow")
            elif idx == 2:
                day_label = t("day_after")
            elif idx == 3:
                # 3 days later
                day_label = t("three_days_later")
                
            with col:
                render_html(f"""
                <div style="text-align: center; background: #F8FAFA; border: 1px solid #ECEEEF; border-radius: 10px; padding: 10px; min-height: 105px;">
                    <div style="font-size: 11px; color: #6C7A81; font-weight: 600; margin-bottom: 6px;">{day_label}</div>
                    <div style="font-size: 26px; margin-bottom: 6px;">{get_weather_icon(day['condition'])}</div>
                    <div style="font-size: 14px; font-weight: 700; color: #1F2E2B;">{day['temp']}°C</div>
                </div>
                """)
                
    return weather
