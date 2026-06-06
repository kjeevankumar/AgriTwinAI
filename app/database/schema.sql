-- Farms Table
CREATE TABLE IF NOT EXISTS farms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farmer_name TEXT NOT NULL,
    location TEXT NOT NULL,
    soil_type TEXT NOT NULL,
    land_area REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Crop Table (associates with farm)
CREATE TABLE IF NOT EXISTS crops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER,
    crop_type TEXT NOT NULL,
    crop_age INTEGER NOT NULL, -- in days
    growth_stage TEXT NOT NULL,
    FOREIGN KEY(farm_id) REFERENCES farms(id)
);

-- Crop Disease Analysis Table
CREATE TABLE IF NOT EXISTS crop_analysis (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER,
    image_path TEXT,
    disease_name_en TEXT,
    disease_name_te TEXT,
    severity TEXT,
    severity_pct REAL DEFAULT 0.0,
    leaf_damage_pct REAL DEFAULT 0.0,
    discoloration_pct REAL DEFAULT 0.0,
    nutrient_deficiency TEXT,
    water_stress TEXT,
    confidence REAL,
    suggested_treatment_en TEXT,
    suggested_treatment_te TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(farm_id) REFERENCES farms(id)
);

-- Recommendations Table
CREATE TABLE IF NOT EXISTS recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER,
    irrigation_advice_en TEXT,
    irrigation_advice_te TEXT,
    fertilizer_advice_en TEXT,
    fertilizer_advice_te TEXT,
    weather_advice_en TEXT,
    weather_advice_te TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(farm_id) REFERENCES farms(id)
);

-- History Logs / Timeline
CREATE TABLE IF NOT EXISTS history_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER,
    event_type TEXT NOT NULL, -- e.g., 'disease_detection', 'irrigation_applied', 'fertilizer_added'
    event_details_en TEXT NOT NULL,
    event_details_te TEXT NOT NULL,
    event_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(farm_id) REFERENCES farms(id)
);

-- Reports Catalog
CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    farm_id INTEGER,
    report_name TEXT NOT NULL,
    language TEXT NOT NULL,
    file_path TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(farm_id) REFERENCES farms(id)
);
