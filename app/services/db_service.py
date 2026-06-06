import os
import sys

# Ensure parent modules can be imported
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import get_connection, init_db

def ensure_db():
    """Run database initialization."""
    init_db()

def create_farm(farmer_name, location, soil_type, land_area):
    """Creates a new farm and returns its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO farms (farmer_name, location, soil_type, land_area) VALUES (?, ?, ?, ?)",
            (farmer_name, location, soil_type, land_area)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_farms():
    """Returns all farms from the database."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM farms ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def add_crop(farm_id, crop_type, crop_age, growth_stage):
    """Adds a crop to a farm."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO crops (farm_id, crop_type, crop_age, growth_stage) VALUES (?, ?, ?, ?)",
            (farm_id, crop_type, crop_age, growth_stage)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_crops(farm_id):
    """Returns crops for a specific farm."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM crops WHERE farm_id = ? ORDER BY id DESC", (farm_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def save_analysis(farm_id, image_path, disease_name_en, disease_name_te, severity, confidence, suggested_treatment_en, suggested_treatment_te, severity_pct=0.0, leaf_damage_pct=0.0, discoloration_pct=0.0, nutrient_deficiency="none", water_stress="none"):
    """Saves a crop analysis result with quantitative leaf parameters."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO crop_analysis 
               (farm_id, image_path, disease_name_en, disease_name_te, severity, severity_pct, leaf_damage_pct, discoloration_pct, nutrient_deficiency, water_stress, confidence, suggested_treatment_en, suggested_treatment_te) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (farm_id, image_path, disease_name_en, disease_name_te, severity, severity_pct, leaf_damage_pct, discoloration_pct, nutrient_deficiency, water_stress, confidence, suggested_treatment_en, suggested_treatment_te)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_latest_analysis(farm_id):
    """Returns the latest analysis for a specific farm."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM crop_analysis WHERE farm_id = ? ORDER BY id DESC LIMIT 1", (farm_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def get_all_analyses(farm_id):
    """Returns all analysis history records for a specific farm."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM crop_analysis WHERE farm_id = ? ORDER BY created_at ASC", (farm_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def save_recommendations(farm_id, irrigation_advice_en, irrigation_advice_te, fertilizer_advice_en, fertilizer_advice_te, weather_advice_en, weather_advice_te):
    """Saves the recommendations generated for a farm."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO recommendations 
               (farm_id, irrigation_advice_en, irrigation_advice_te, fertilizer_advice_en, fertilizer_advice_te, weather_advice_en, weather_advice_te) 
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (farm_id, irrigation_advice_en, irrigation_advice_te, fertilizer_advice_en, fertilizer_advice_te, weather_advice_en, weather_advice_te)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_latest_recommendations(farm_id):
    """Returns the latest recommendations for a farm."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM recommendations WHERE farm_id = ? ORDER BY id DESC LIMIT 1", (farm_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()

def add_history_log(farm_id, event_type, event_details_en, event_details_te):
    """Adds a timeline history event."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO history_logs (farm_id, event_type, event_details_en, event_details_te) VALUES (?, ?, ?, ?)",
            (farm_id, event_type, event_details_en, event_details_te)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_history_logs(farm_id):
    """Returns history logs for a farm."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM history_logs WHERE farm_id = ? ORDER BY event_date DESC", (farm_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def save_report(farm_id, report_name, language, file_path):
    """Saves report details to database."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO reports (farm_id, report_name, language, file_path) VALUES (?, ?, ?, ?)",
            (farm_id, report_name, language, file_path)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()

def get_reports(farm_id):
    """Returns all PDF reports for a farm."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM reports WHERE farm_id = ? ORDER BY id DESC", (farm_id,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

def get_latest_batch_analyses(farm_id):
    """Returns all analyses from the latest upload batch using a robust datetime grouping."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM crop_analysis WHERE farm_id = ? ORDER BY id DESC LIMIT 10", (farm_id,))
        rows = [dict(r) for r in cursor.fetchall()]
        if not rows:
            return []
            
        import datetime
        def parse_time(t_str):
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S"):
                try:
                    return datetime.datetime.strptime(t_str.split(".")[0], fmt)
                except ValueError:
                    continue
            return datetime.datetime.now()
            
        latest_time = parse_time(rows[0]["created_at"])
        batch = []
        for r in rows:
            r_time = parse_time(r["created_at"])
            if abs((latest_time - r_time).total_seconds()) <= 5:
                batch.append(r)
        return batch[::-1] # return in chronological order
    finally:
        conn.close()
