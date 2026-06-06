import os
import streamlit as st

class PredictionPipeline:
    @staticmethod
    def calculate_metrics(farm_context, weather_data):
        """
        Calculates all dashboard metrics dynamically based on crop analysis data,
        crop profile details, and local weather.
        No hardcoded values.
        """
        # 1. Extract crop parameters
        crop_type = farm_context.get("crop_type", "Rice")
        crop_age = int(farm_context.get("crop_age", 30))
        growth_stage = farm_context.get("growth_stage", "Vegetative")
        land_area = float(farm_context.get("land_area", 2.0))
        
        # 2. Extract latest analysis properties
        # If no analysis exists, we assume a baseline healthy crop
        disease_name = farm_context.get("disease_name", "None")
        
        severity_pct = 0.0
        leaf_damage_pct = 0.0
        discoloration_pct = 0.0
        nutrient_deficiency = "none"
        water_stress_symptoms = "none"
        
        # Check if we have complete details in farm_context (from the DB record)
        latest_analysis = farm_context.get("latest_analysis_dict")
        if latest_analysis:
            disease_name = latest_analysis.get("disease_name_en", "Healthy Leaf")
            severity_pct = float(latest_analysis.get("severity_pct", 0.0))
            leaf_damage_pct = float(latest_analysis.get("leaf_damage_pct", 0.0))
            discoloration_pct = float(latest_analysis.get("discoloration_pct", 0.0))
            nutrient_deficiency = latest_analysis.get("nutrient_deficiency", "none").lower()
            water_stress_symptoms = latest_analysis.get("water_stress", "none").lower()
        else:
            # Fallback if context is minimal
            if "none" not in disease_name.lower() and "healthy" not in disease_name.lower():
                severity_pct = 35.0
                leaf_damage_pct = 15.0
                discoloration_pct = 20.0
                
        # 3. Extract weather inputs
        temp = float(weather_data.get("current_temp", 26.0))
        rain_prob = float(weather_data.get("rain_probability", 70.0))
        
        # --- DYNAMIC DISEASE RISK ---
        if "healthy" in disease_name.lower() or disease_name == "None":
            # Baseline risk for healthy crops fluctuates slightly with rain probability (humidity encourages fungi)
            disease_risk = 8.0 + (rain_prob * 0.1)
        else:
            # Scales directly with severity and discoloration
            disease_risk = 15.0 + (severity_pct * 0.6) + (discoloration_pct * 0.2)
            
        disease_risk = max(min(disease_risk, 95.0), 5.0)
        
        # --- DYNAMIC WATER STATUS (WATER STRESS %) ---
        # Base water stress starts at 12%
        water_stress = 12.0
        
        # Add symptom inputs
        if "curling" in water_stress_symptoms or "curl" in water_stress_symptoms:
            water_stress += 35.0
        if "wilting" in water_stress_symptoms or "wilt" in water_stress_symptoms:
            water_stress += 45.0
            
        # Weather adjustments
        if temp > 30.0:
            water_stress += (temp - 30.0) * 4.0 # High heat increases evaporation
        if rain_prob < 25.0:
            water_stress += 15.0 # Low rain forecast increases drought risk
        elif rain_prob > 65.0:
            water_stress -= 20.0 # High rain forecast lowers stress
            
        # Growth stage sensitivity
        stage_clean = growth_stage.lower()
        if "flower" in stage_clean:
            water_stress += 10.0 # Flowering needs more water
        elif "matur" in stage_clean or "harvest" in stage_clean:
            water_stress -= 15.0 # Mature crops need less water
            
        water_stress = max(min(water_stress, 95.0), 5.0)
        
        # --- DYNAMIC FERTILIZER RECOMMENDATION ---
        # Map symptoms to deficiencies and formulate recommendations
        fert_rec = {}
        if "yellow leaves" in nutrient_deficiency or "yellowing" in nutrient_deficiency:
            fert_rec["type_en"] = "Urea / Nitrogen Boost"
            fert_rec["type_te"] = "యూరియా / నత్రజని బూస్ట్"
            fert_rec["qty_en"] = f"{int(20 * land_area)} Kg"
            fert_rec["qty_te"] = f"{int(20 * land_area)} Kg"
            fert_rec["reason_en"] = "Yellow leaves indicate Nitrogen Deficiency. Nitrogen is essential for leafy vegetative growth."
            fert_rec["reason_te"] = "ఆకులు పసుపు రంగులోకి మారడం నత్రజని లోపాన్ని సూచిస్తుంది. ఆకుపచ్చని ఎదుగుదలకు నత్రజని అవసరం."
        elif "purple leaves" in nutrient_deficiency or "purpling" in nutrient_deficiency:
            fert_rec["type_en"] = "Single Super Phosphate (SSP) / NPK 19-19-19"
            fert_rec["type_te"] = "సింగిల్ సూపర్ ఫాస్ఫేట్ (SSP) / NPK 19-19-19"
            fert_rec["qty_en"] = f"{int(25 * land_area)} Kg"
            fert_rec["qty_te"] = f"{int(25 * land_area)} Kg"
            fert_rec["reason_en"] = "Purple leaves suggest Phosphorus Deficiency, which stalls root development."
            fert_rec["reason_te"] = "ఆకులు ఊదా రంగులోకి మారడం భాస్వరం లోపాన్ని సూచిస్తుంది. ఇది వేర్ల ఎదుగుదలను నిరోధిస్తుంది."
        elif "burnt edges" in nutrient_deficiency or "brown edges" in nutrient_deficiency:
            fert_rec["type_en"] = "Muriate of Potash (MOP)"
            fert_rec["type_te"] = "మ్యూరియేట్ ఆఫ్ పొటాష్ (MOP)"
            fert_rec["qty_en"] = f"{int(15 * land_area)} Kg"
            fert_rec["qty_te"] = f"{int(15 * land_area)} Kg"
            fert_rec["reason_en"] = "Burnt/brown leaf edges represent Potassium Deficiency, reducing plant stress resistance."
            fert_rec["reason_te"] = "ఆకు అంచులు ఎండిపోవడం పొటాషియం లోపాన్ని సూచిస్తుంది. ఇది మొక్కల వ్యాధి నిరోధకతను తగ్గిస్తుంది."
        else:
            # Fallback to growth stage recommendations
            if "seed" in stage_clean:
                fert_rec["type_en"] = "Organic Compost"
                fert_rec["type_te"] = "సేంద్రీయ ఎరువు / కంపోస్ట్"
                fert_rec["qty_en"] = f"{int(10 * land_area)} Kg"
                fert_rec["qty_te"] = f"{int(10 * land_area)} Kg"
                fert_rec["reason_en"] = "Seedling stage requires organic matter to enrich soil microbiology."
                fert_rec["reason_te"] = "మొలక దశలో నేల మైక్రోబయాలజీని పెంచడానికి సేంద్రీయ పదార్థాలు అవసరం."
            elif "flower" in stage_clean:
                fert_rec["type_en"] = "Potash (MOP) & Boron"
                fert_rec["type_te"] = "పొటాష్ (MOP) మరియు బోరాన్"
                fert_rec["qty_en"] = f"{int(15 * land_area)} Kg"
                fert_rec["qty_te"] = f"{int(15 * land_area)} Kg"
                fert_rec["reason_en"] = "Flowering stage requires Potassium and Boron to boost flower and seed settings."
                fert_rec["reason_te"] = "పూత దశలో పూత నిలవడానికి మరియు గింజ కట్టడానికి పొటాషియం మరియు బోరాన్ అవసరం."
            elif "matur" in stage_clean or "harvest" in stage_clean:
                fert_rec["type_en"] = "Not Required"
                fert_rec["type_te"] = "ఎరువులు అవసరం లేదు"
                fert_rec["qty_en"] = "0 Kg"
                fert_rec["qty_te"] = "0 Kg"
                fert_rec["reason_en"] = "Crop has reached maturity. Additional fertilizer degrades quality before harvest."
                fert_rec["reason_te"] = "పంట పక్వ దశకు చేరుకుంది. ఇప్పుడు ఎరువులు వేస్తే పంట నాణ్యత దెబ్బతింటుంది."
            else:
                # Vegetative stage default
                fert_rec["type_en"] = "Balanced NPK (19:19:19)"
                fert_rec["type_te"] = "NPK (19:19:19)"
                fert_rec["qty_en"] = f"{int(20 * land_area)} Kg"
                fert_rec["qty_te"] = f"{int(20 * land_area)} Kg"
                fert_rec["reason_en"] = "Vegetative growth stage benefits from a balanced macro-nutrient supply."
                fert_rec["reason_te"] = "శాఖీయ దశలో సమతుల్య స్థూల పోషకాల సరఫరా పంటకు ప్రయోజనం చేకూరుస్తుంది."

        # Add weather timing warnings
        if rain_prob > 60.0:
            fert_rec["timing_en"] = "Delay application. Apply only after rainfall."
            fert_rec["timing_te"] = "వాయిదా వేయండి. వర్షం తగ్గిన తర్వాత మాత్రమే వేయండి."
            fert_rec["warning_en"] = "Do not apply before rain to prevent runoff washout."
            fert_rec["warning_te"] = "వర్షపు నీటితో ఎరువులు కొట్టుకుపోకుండా నిరోధించడానికి వర్షానికి ముందు వేయకండి."
        else:
            fert_rec["timing_en"] = "Apply during morning hours."
            fert_rec["timing_te"] = "ఉదయం పూట వేయండి."
            fert_rec["warning_en"] = "Ensure soil has moderate moisture before applying."
            fert_rec["warning_te"] = "వేసే ముందు నేలలో తగినంత తేమ ఉండేలా చూసుకోండి."

        # --- DYNAMIC YIELD PREDICTION ---
        crop_baselines = {
            "rice": 5.2,
            "cotton": 2.6,
            "chilli": 3.4,
            "maize": 6.2
        }
        baseline = crop_baselines.get(crop_type.lower(), 4.5)
        
        # Deductions
        severity_deduction = baseline * (severity_pct / 100.0) * 0.45
        water_deduction = baseline * (water_stress / 100.0) * 0.25
        
        # Weather hazard deduction (heavy maturity rain)
        weather_deduction = 0.0
        if rain_prob > 80.0 and ("matur" in stage_clean or "harvest" in stage_clean):
            weather_deduction = baseline * 0.15 # Rot damage
            
        expected_yield = baseline - severity_deduction - water_deduction - weather_deduction
        expected_yield = max(expected_yield, baseline * 0.15) # Minimum yield
        
        yield_reduction_pct = ((baseline - expected_yield) / baseline) * 100.0
        if yield_reduction_pct > 40.0:
            yield_risk = "High"
            yield_risk_te = "ఎక్కువ"
        elif yield_reduction_pct > 15.0:
            yield_risk = "Moderate"
            yield_risk_te = "మోస్తరు"
        else:
            yield_risk = "Low"
            yield_risk_te = "తక్కువ"
            
        # --- DYNAMIC FARM HEALTH SCORE ---
        # Weighted risk calculation
        disease_weight = 0.40
        water_weight = 0.25
        weather_weight = 0.15
        damage_weight = 0.20
        
        weather_risk = max(rain_prob - 10.0, 10.0)
        
        weighted_risk = (
            (disease_risk * disease_weight) +
            (water_stress * water_weight) +
            (weather_risk * weather_weight) +
            (leaf_damage_pct * damage_weight)
        )
        
        health_score = 100.0 - weighted_risk
        health_score = max(min(health_score, 100.0), 5.0)
        
        return {
            "farm_health_score": int(health_score),
            "disease_risk": int(disease_risk),
            "water_stress_percent": int(water_stress),
            "water_status_en": "High Stress" if water_stress > 60 else ("Moderate Stress" if water_stress > 25 else "Low Stress"),
            "water_status_te": "ఎక్కువ ఒత్తిడి" if water_stress > 60 else ("మధ్యస్థ ఒత్తిడి" if water_stress > 25 else "తక్కువ ఒత్తిడి"),
            "expected_yield": round(expected_yield, 2),
            "yield_risk_en": yield_risk,
            "yield_risk_te": yield_risk_te,
            "fertilizer": fert_rec,
            "weather_risk_percent": int(weather_risk),
            "nutrient_status_percent": int(max(100.0 - (discoloration_pct * 1.5), 15.0))
        }
