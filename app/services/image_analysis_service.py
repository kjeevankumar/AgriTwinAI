import os
import json
import streamlit as st
from PIL import Image
import io
import hashlib
from services.gemini_service import model_vision

class ImageAnalysisService:
    @staticmethod
    def analyze_batch(image_files, crop_type, engine=None):
        """
        Analyzes a list of image files.
        Aggregates results (averaging severity percentages, unioning symptoms).
        """
        if not engine:
            # Fall back to environment variable or streamlit secret
            engine = os.getenv("INFERENCE_ENGINE", "gemini")
            try:
                if "INFERENCE_ENGINE" in st.secrets:
                    engine = st.secrets["INFERENCE_ENGINE"]
            except Exception:
                pass
                
        results = []
        for img_file in image_files:
            if engine.lower() == "cnn":
                res = CNNImageAnalyzer.analyze(img_file, crop_type)
            else:
                res = GeminiImageAnalyzer.analyze(img_file, crop_type)
            results.append(res)
            
        if not results:
            return None
            
        # Aggregate results
        aggregated = ImageAnalysisService._aggregate(results, crop_type)
        return {
            "individual_results": results,
            "aggregated": aggregated
        }
        
    @staticmethod
    def _aggregate(results, crop_type):
        """Helper to mathematically aggregate multi-image diagnostic features."""
        n = len(results)
        
        # Averages
        avg_severity = sum(r["severity_pct"] for r in results) / n
        avg_leaf_damage = sum(r["leaf_damage_pct"] for r in results) / n
        avg_discoloration = sum(r["discoloration_pct"] for r in results) / n
        avg_confidence = sum(r["confidence"] for r in results) / n
        
        # Symptoms Union (filtering out 'none')
        nutrient_symptoms = set()
        water_symptoms = set()
        for r in results:
            for s in r["nutrient_deficiency"].split(","):
                s_clean = s.strip().lower()
                if s_clean and s_clean != "none":
                    nutrient_symptoms.add(s_clean)
            for s in r["water_stress"].split(","):
                s_clean = s.strip().lower()
                if s_clean and s_clean != "none":
                    water_symptoms.add(s_clean)
                    
        def_str = ", ".join(nutrient_symptoms) if nutrient_symptoms else "none"
        water_str = ", ".join(water_symptoms) if water_symptoms else "none"
        
        # Majority disease vote (or highest severity)
        disease_counts = {}
        for r in results:
            d = r["disease_name_en"]
            disease_counts[d] = disease_counts.get(d, 0) + 1
        most_common_disease = max(disease_counts, key=disease_counts.get)
        
        # Retrieve the representative full analysis for that disease
        rep = next(r for r in results if r["disease_name_en"] == most_common_disease)
        
        # Determine aggregate severity label
        if avg_severity > 60:
            sev_lbl = "High"
        elif avg_severity > 25:
            sev_lbl = "Moderate"
        else:
            sev_lbl = "Low"
            
        return {
            "disease_name_en": rep["disease_name_en"],
            "disease_name_te": rep["disease_name_te"],
            "severity": sev_lbl,
            "severity_pct": round(avg_severity, 1),
            "leaf_damage_pct": round(avg_leaf_damage, 1),
            "discoloration_pct": round(avg_discoloration, 1),
            "nutrient_deficiency": def_str,
            "water_stress": water_str,
            "confidence": round(avg_confidence, 1),
            "treatment_en": rep["treatment_en"],
            "treatment_te": rep["treatment_te"],
            "prevention_en": rep["prevention_en"],
            "prevention_te": rep["prevention_te"]
        }


class GeminiImageAnalyzer:
    @staticmethod
    def analyze(image_file, crop_type="Rice"):
        """
        Analyzes a single leaf image using Gemini Vision (gemini-2.5-flash).
        Extracts detailed quantitative metrics.
        """
        if not model_vision:
            # Fall back to CNN simulation if Gemini is not configured
            return CNNImageAnalyzer.analyze(image_file, crop_type)
            
        try:
            # Rewind file pointer if needed
            if hasattr(image_file, 'seek'):
                image_file.seek(0)
            img = Image.open(image_file)
            
            prompt = f"""
            Analyze this crop leaf image. The farmer indicates the crop type is {crop_type}.
            Detect diseases, leaf damage, discoloration, nutrient deficiency symptoms, and water stress.
            
            You MUST respond ONLY with a valid JSON block of this structure:
            {{
                "disease_name_en": "Name of disease in English. If healthy, use 'Healthy Leaf'",
                "disease_name_te": "Name of disease in Telugu script.",
                "severity": "Low" or "Moderate" or "High",
                "severity_pct": 35.0,  // Numeric value between 0.0 and 100.0
                "leaf_damage_pct": 20.0, // Numeric value between 0.0 and 100.0 representing eaten/punctured area
                "discoloration_pct": 15.0, // Numeric value between 0.0 and 100.0 representing yellowing/browning area
                "nutrient_deficiency": "yellow leaves" or "purple leaves" or "burnt edges" or "none" (comma-separated list of symptoms if multiple),
                "water_stress": "leaf curling" or "wilting" or "none" (comma-separated list of symptoms if multiple),
                "confidence": 88.0, // confidence percentage
                "treatment_en": "Suggested treatment in English",
                "treatment_te": "Suggested treatment in Telugu script",
                "prevention_en": "Prevention methods in English",
                "prevention_te": "Prevention methods in Telugu script"
            }}
            
            Keep your JSON response raw, with no markdown or ```json code blocks.
            Ensure values are scientifically sound based on visual leaf characteristics.
            """
            
            response = model_vision.generate_content([prompt, img])
            response_text = response.text.strip()
            
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            response_text = response_text.strip()
            
            data = json.loads(response_text)
            
            # Type safety
            data["severity_pct"] = float(data.get("severity_pct", 0.0))
            data["leaf_damage_pct"] = float(data.get("leaf_damage_pct", 0.0))
            data["discoloration_pct"] = float(data.get("discoloration_pct", 0.0))
            data["confidence"] = float(data.get("confidence", 85.0))
            
            return data
        except Exception as e:
            print(f"Gemini Analysis Error: {e}. Falling back to CNN simulation.")
            return CNNImageAnalyzer.analyze(image_file, crop_type)


class CNNImageAnalyzer:
    @staticmethod
    def analyze(image_file, crop_type="Rice"):
        """
        Simulated local CNN model classifier.
        Generates consistent, deterministic output based on the image bytes hash.
        """
        try:
            if hasattr(image_file, 'seek'):
                image_file.seek(0)
                img_bytes = image_file.read()
                image_file.seek(0)
            else:
                img_bytes = b"dummy"
        except Exception:
            img_bytes = b"dummy"
            
        # Create a deterministic hash of the image content
        hasher = hashlib.md5(img_bytes)
        val = int(hasher.hexdigest(), 16)
        
        crop_lower = crop_type.lower()
        
        # Deterministic simulation values (seed based on image hash value)
        severity_val = 15.0 + (val % 75)  # 15% to 90%
        damage_val = 5.0 + ((val // 3) % 45) # 5% to 50%
        disc_val = 10.0 + ((val // 7) % 60)  # 10% to 70%
        confidence_val = 78.0 + (val % 20)  # 78% to 98%
        
        # Decide disease based on hash mod
        disease_choice = val % 3
        
        if "rice" in crop_lower:
            if disease_choice == 0:
                return {
                    "disease_name_en": "Leaf Spot",
                    "disease_name_te": "ఆకు మచ్చ (Leaf Spot)",
                    "severity": "Moderate" if severity_val < 60 else "High",
                    "severity_pct": round(severity_val, 1),
                    "leaf_damage_pct": round(damage_val, 1),
                    "discoloration_pct": round(disc_val, 1),
                    "nutrient_deficiency": "yellow leaves" if val % 2 == 0 else "none",
                    "water_stress": "leaf curling" if val % 3 == 0 else "none",
                    "confidence": round(confidence_val, 1),
                    "treatment_en": "Apply carbendazim fungicide. Clear stagnant water from the base.",
                    "treatment_te": "కార్బెండజిమ్ శిలీంద్రనాశకాన్ని పిచికారీ చేయండి. మొదళ్లలో నిలిచిన నీటిని తొలగించండి.",
                    "prevention_en": "Ensure proper spacing and balanced nitrogen fertilization.",
                    "prevention_te": "తగిన దూరం పాటించండి మరియు సమతుల్య నత్రజని ఎరువులు వేయండి."
                }
            elif disease_choice == 1:
                return {
                    "disease_name_en": "Bacterial Leaf Blight",
                    "disease_name_te": "బ్యాక్టీరియా ఆకు తెగులు",
                    "severity": "High" if severity_val > 50 else "Moderate",
                    "severity_pct": round(severity_val, 1),
                    "leaf_damage_pct": round(damage_val, 1),
                    "discoloration_pct": round(disc_val, 1),
                    "nutrient_deficiency": "burnt edges" if val % 2 == 0 else "none",
                    "water_stress": "wilting" if val % 3 == 0 else "none",
                    "confidence": round(confidence_val, 1),
                    "treatment_en": "Spray copper oxychloride combined with streptocycline.",
                    "treatment_te": "కాపర్ ఆక్సిక్లోరైడ్ మరియు స్ట్రెప్టోసైక్లిన్ మిశ్రమాన్ని పిచికారీ చేయండి.",
                    "prevention_en": "Avoid excess nitrogen fertilizer. Use resistant seed varieties.",
                    "prevention_te": "అదనపు నత్రజని వాడకాన్ని తగ్గించండి. తట్టుకోగల విత్తనాలను వాడండి."
                }
            else:
                return {
                    "disease_name_en": "Healthy Leaf",
                    "disease_name_te": "ఆరోగ్యకరమైన ఆకు",
                    "severity": "Low",
                    "severity_pct": round(5.0 + (val % 8), 1), # 5% to 13%
                    "leaf_damage_pct": round(1.0 + (val % 5), 1),
                    "discoloration_pct": round(2.0 + (val % 6), 1),
                    "nutrient_deficiency": "none",
                    "water_stress": "none",
                    "confidence": round(92.0 + (val % 7), 1),
                    "treatment_en": "Crop leaf appears healthy. Continue standard schedules.",
                    "treatment_te": "పంట ఆకు ఆరోగ్యంగా ఉంది. సాధారణ సంరక్షణ పద్ధతులు కొనసాగించండి.",
                    "prevention_en": "Maintain regular weeding and scouting cycles.",
                    "prevention_te": "క్రమం తప్పకుండా కలుపు తీయడం మరియు పరిశీలించడం కొనసాగించండి."
                }
        elif "cotton" in crop_lower:
            if disease_choice == 0:
                return {
                    "disease_name_en": "Alternaria Leaf Spot",
                    "disease_name_te": "ఆల్టర్నేరియా ఆకు మచ్చ తెగులు",
                    "severity": "Moderate",
                    "severity_pct": round(severity_val, 1),
                    "leaf_damage_pct": round(damage_val, 1),
                    "discoloration_pct": round(disc_val, 1),
                    "nutrient_deficiency": "purple leaves" if val % 2 == 0 else "none",
                    "water_stress": "leaf curling",
                    "confidence": round(confidence_val, 1),
                    "treatment_en": "Spray Mancozeb at 2.5g per liter of water.",
                    "treatment_te": "లీటర్ నీటికి 2.5 గ్రాముల మ్యాంకోజెబ్ కలిపి పిచికారీ చేయండి.",
                    "prevention_en": "Deep summer plowing and crop rotation.",
                    "prevention_te": "లోతైన వేసవి దుక్కులు మరియు పంట మార్పిడి చేపట్టండి."
                }
            else:
                return {
                    "disease_name_en": "Healthy Leaf",
                    "disease_name_te": "ఆరోగ్యకరమైన ఆకు",
                    "severity": "Low",
                    "severity_pct": round(4.0 + (val % 7), 1),
                    "leaf_damage_pct": round(1.0 + (val % 4), 1),
                    "discoloration_pct": round(1.0 + (val % 5), 1),
                    "nutrient_deficiency": "none",
                    "water_stress": "none",
                    "confidence": round(94.0 + (val % 5), 1),
                    "treatment_en": "Healthy leaf tissue. Apply regular irrigation.",
                    "treatment_te": "ఆరోగ్యకరమైన ఆకు కణజాలం. క్రమం తప్పకుండా నీటిపారుదల చేయండి.",
                    "prevention_en": "Scout weekly for pests like aphids.",
                    "prevention_te": "పేనుబంక తెగుళ్లు కోసం వారానికి ఒకసారి పరిశీలించండి."
                }
        else:
            # Fallback for Chilli / Maize / General
            if disease_choice == 0:
                return {
                    "disease_name_en": "Leaf Rust",
                    "disease_name_te": "ఆకు తుప్పు తెగులు",
                    "severity": "Moderate",
                    "severity_pct": round(severity_val, 1),
                    "leaf_damage_pct": round(damage_val, 1),
                    "discoloration_pct": round(disc_val, 1),
                    "nutrient_deficiency": "burnt edges",
                    "water_stress": "none",
                    "confidence": round(confidence_val, 1),
                    "treatment_en": "Spray copper oxychloride or sulfur fungicide.",
                    "treatment_te": "కాపర్ ఆక్సిక్లోరైడ్ లేదా గంధకపు శిలీంద్రనాశకాన్ని పిచికారీ చేయండి.",
                    "prevention_en": "Keep area clean and drain stagnant water.",
                    "prevention_te": "పొలం పరిసరాలను శుభ్రంగా ఉంచండి మరియు అదనపు నీటిని తీసేయండి."
                }
            else:
                return {
                    "disease_name_en": "Healthy Leaf",
                    "disease_name_te": "ఆరోగ్యకరమైన ఆకు",
                    "severity": "Low",
                    "severity_pct": round(3.0 + (val % 6), 1),
                    "leaf_damage_pct": round(0.5 + (val % 4), 1),
                    "discoloration_pct": round(1.0 + (val % 3), 1),
                    "nutrient_deficiency": "none",
                    "water_stress": "none",
                    "confidence": round(95.0 + (val % 4), 1),
                    "treatment_en": "Healthy plant. Maintain standard care.",
                    "treatment_te": "ఆరోగ్యకరమైన మొక్క. సాధారణ సంరక్షణను కొనసాగించండి.",
                    "prevention_en": " scout fields consistently.",
                    "prevention_te": "పొలాలను క్రమం తప్పకుండా పరిశీలించండి."
                }
