import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Ensure parent modules can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.language_manager import t, render_html, translate_crop, translate_soil, translate_stage

def generate_pdf_report(farm_data, crop_data, weather_data, analysis_data, recommendation_data, health_score, language="en"):
    """
    Generates a structured PDF report for the farm.
    Saves it to assets/reports/ and returns the absolute file path.
    """
    # Create reports directory in workspace
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    reports_dir = os.path.join(base_dir, "assets", "reports")
    os.makedirs(reports_dir, exist_ok=True)
    
    file_name = f"AgriTwin_Report_{farm_data.get('id', 'temp')}_{language}.pdf"
    file_path = os.path.join(reports_dir, file_name)
    
    # Setup document
    doc = SimpleDocTemplate(
        file_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    story = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Define color palette (matching modern agricultural UI green theme)
    primary_color = colors.HexColor("#0D5C34") # dark forest green
    secondary_color = colors.HexColor("#1A8754") # bright leaf green
    text_color = colors.HexColor("#2A3439") # charcoal
    bg_light = colors.HexColor("#F4F6F5") # light grey-green
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=primary_color,
        spaceAfter=15
    )
    
    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        textColor=secondary_color,
        spaceBefore=12,
        spaceAfter=6,
        borderColor=primary_color,
        borderWidth=1,
        borderPadding=2
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=text_color,
        spaceAfter=6,
        leading=14
    )
    
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=text_color,
        leftIndent=15,
        spaceAfter=4,
        leading=13
    )
    
    # Header Banner Table
    title_text = "AgriTwin AI - Digital Farm Twin Report" if language == "en" else "అగ్రిట్విన్ AI - వ్యవసాయ ఆరోగ్య నివేదిక"
    tagline_text = "Telugu-First Digital Farm Twin & Agricultural Intelligence Platform" if language == "en" else "స్మార్ట్ వ్యవసాయం కోసం డిజిటల్ ఫార్మ్ ట్విన్"
    
    header_data = [
        [Paragraph(f"<b>{title_text}</b>", title_style)],
        [Paragraph(tagline_text, body_style)]
    ]
    header_table = Table(header_data, colWidths=[540])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_light),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('TOPPADDING', (0,0), (-1,-1), 10),
        ('LEFTPADDING', (0,0), (-1,-1), 15),
        ('LINEBELOW', (0,1), (-1,1), 2, primary_color),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 15))
    
    # Farm Profile & Current State
    farm_info_title = "Farm Information" if language == "en" else "వ్యవసాయ వివరాలు"
    story.append(Paragraph(farm_info_title, section_heading))
    
    # Set localized variables
    f_name = farm_data.get("farmer_name", "Ramesh")
    f_loc = farm_data.get("location", "Guntur")
    f_soil = translate_soil(farm_data.get("soil_type", "Clay"))
    f_area = f"{farm_data.get('land_area', 2.0)} Acres" if language == "en" else f"{farm_data.get('land_area', 2.0)} ఎకరాలు"
    c_type = translate_crop(crop_data.get("crop_type", "Rice"))
    c_age = f"{crop_data.get('crop_age', 30)} Days" if language == "en" else f"{crop_data.get('crop_age', 30)} రోజులు"
    c_stage = translate_stage(crop_data.get("growth_stage", "Vegetative"))
    
    profile_data = [
        ["Farmer Name / రైతు పేరు:", f_name, "Location / ప్రాంతం:", f_loc],
        ["Soil Type / నేల రకం:", f_soil, "Land Area / వైశాల్యం:", f_area],
        ["Crop Type / పంట రకం:", c_type, "Crop Age / పంట వయస్సు:", c_age],
        ["Growth Stage / పెరుగుదల దశ:", c_stage, "Farm Health Score / పంట ఆరోగ్య స్కోరు:", f"{health_score}/100"]
    ]
    
    profile_table = Table(profile_data, colWidths=[135, 135, 135, 135])
    profile_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('TEXTCOLOR', (0,0), (-1,-1), text_color),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(profile_table)
    story.append(Spacer(1, 15))
    
    # Crop Health & Disease Analysis
    disease_title = "Crop Disease Analysis" if language == "en" else "పంట తెగులు విశ్లేషణ"
    story.append(Paragraph(disease_title, section_heading))
    
    dis_name = analysis_data.get("disease_name_en") if language == "en" else analysis_data.get("disease_name_te")
    if not dis_name:
        dis_name = "Healthy Leaf (ఆరోగ్యకరమైన ఆకు)"
        
    sev = analysis_data.get("severity", "Low")
    conf = f"{int(analysis_data.get('confidence', 100))}%"
    treat = analysis_data.get("suggested_treatment_en") if language == "en" else analysis_data.get("suggested_treatment_te")
    prev = analysis_data.get("prevention_en") if language == "en" else analysis_data.get("prevention_te")
    
    disease_data = [
        ["Detected Condition:", dis_name],
        ["Severity Level:", sev],
        ["Confidence Score:", conf],
        ["Suggested Treatment:", treat or "None required."],
        ["Prevention Methods:", prev or "Continue standard practices."]
    ]
    
    disease_table = Table(disease_data, colWidths=[120, 420])
    disease_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('PADDING', (0,0), (-1,-1), 6),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(disease_table)
    story.append(Spacer(1, 15))
    
    # Irrigation & Fertilizer Recommendation
    recs_title = "Smart Farm Advisory & Inputs" if language == "en" else "నీటిపారుదల మరియు ఎరువుల సిఫార్సులు"
    story.append(Paragraph(recs_title, section_heading))
    
    irr_advice = recommendation_data.get("irrigation_advice_en") if language == "en" else recommendation_data.get("irrigation_advice_te")
    fer_advice = recommendation_data.get("fertilizer_advice_en") if language == "en" else recommendation_data.get("fertilizer_advice_te")
    
    adv_data = [
        ["Irrigation Advice:", irr_advice or "Monitor weather before irrigation."],
        ["Fertilizer Advice:", fer_advice or "Apply fertilizers based on soil tests."]
    ]
    adv_table = Table(adv_data, colWidths=[120, 420])
    adv_table.setStyle(TableStyle([
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('PADDING', (0,0), (-1,-1), 6),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(adv_table)
    story.append(Spacer(1, 15))
    
    # Weather Forecast
    weather_title = "Weather Summary (Guntur)" if language == "en" else "వాతావరణ నివేదిక"
    story.append(Paragraph(weather_title, section_heading))
    
    w_temp = f"{weather_data.get('current_temp', 26)}C"
    w_cond = weather_data.get('condition', 'Light Rain')
    w_hum = f"{weather_data.get('humidity', 82)}%"
    w_wind = f"{weather_data.get('wind_speed', 12)} km/h"
    w_prob = f"{weather_data.get('rain_probability', 70)}%"
    
    weather_summary_text = f"Current Condition: {w_cond} | Temperature: {w_temp} | Humidity: {w_hum} | Wind Speed: {w_wind} | Rain Probability: {w_prob}"
    story.append(Paragraph(weather_summary_text, body_style))
    story.append(Spacer(1, 5))
    
    # Forecast table
    forecast_headers = ["Day", "Temperature", "Weather Condition"]
    forecast_rows = [forecast_headers]
    for day in weather_data.get("forecast", []):
        forecast_rows.append([day["date"], f"{day['temp']}C", day["condition"]])
        
    forecast_table = Table(forecast_rows, colWidths=[180, 180, 180])
    forecast_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), primary_color),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('PADDING', (0,0), (-1,-1), 5),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(forecast_table)
    
    # Build document
    doc.build(story)
    return file_path
