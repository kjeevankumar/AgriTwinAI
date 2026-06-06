# AgriTwin AI

## Telugu-First Digital Farm Twin & Agricultural Intelligence Platform

AgriTwin AI is a multilingual agricultural intelligence platform that provides a Digital Farm Twin overview, enabling farmers to make data-backed choices on crop diseases, irrigation timings, fertilizer distributions, weather impacts, and yield estimations. 

The application is built with a **Telugu-First** mindset: the interface, advisors, reports, and voice assistants switch instantly between Telugu (తెలుగు) and English without page refreshes.

---

## Folder Structure

```
c:\Users\Lenovo\Downloads\Hackalytics\
├── app/
│   ├── main.py                          # Main Streamlit App Entrypoint
│   ├── components/                      # UI Components
│   │   ├── dashboard.py                 # Primary layout grid
│   │   ├── disease_module.py            # Crop Disease analyzer
│   │   ├── irrigation_module.py         # Smart irrigation advisor
│   │   ├── fertilizer_module.py         # Fertilizer scheduler
│   │   ├── satellite_module.py          # Satellite NDVI & Veg Health bars
│   │   ├── weather_module.py            # Weather forecast component
│   │   ├── yield_prediction.py          # Expected yield charts
│   │   ├── advisor_module.py            # AI Advisor Chat interface
│   │   ├── voice_assistant.py           # Audio voice control panel
│   │   ├── history_module.py            # Historical timeline log
│   │   └── reports_module.py            # Reports catalog
│   ├── services/                        # Integrations & Core Logic
│   │   ├── db_service.py                # Database wrapper (SQLite)
│   │   ├── gemini_service.py            # Gemini API (Vision + Chat)
│   │   ├── weather_service.py           # OpenWeather API
│   │   ├── satellite_service.py         # Satellite telemetry simulator
│   │   └── voice_service.py             # Speech-to-Text & gTTS wrapper
│   ├── utils/                           # Core utilities
│   │   ├── language_manager.py          # Locale & Translation dictionary loader
│   │   └── pdf_generator.py             # ReportLab PDF compile engine
│   ├── database/                        # Database schemas
│   │   ├── schema.sql                   # SQL tables creation script
│   │   └── connection.py                # DB connection engine
│   └── translations/                    # Translation resource files
│       ├── en.py                        # English interface texts
│       └── te.py                        # Telugu interface texts
├── assets/                              # Style files and local attachments
│   └── styles.css                       # Premium custom styling sheet
├── requirements.txt                     # Python packages list
├── .env.example                         # Environment keys template
└── README.md                            # Documentation
```

---

## Database Design

The local database uses SQLite (`agritwin.db`), initialized automatically on startup with the following tables:

1. **`farms`**: Holds farmer profile metadata (Farmer Name, Village Location, Land Area, Soil Type).
2. **`crops`**: Linked to `farms`. Stores active Crop Type (Rice, Cotton, etc.), Crop Age in days, and Growth Stage.
3. **`crop_analysis`**: Logging table for crop disease diagnostics (disease name, severity, confidence, treatment/prevention steps in English and Telugu, local uploaded file path).
4. **`recommendations`**: Stores generated recommendations history for irrigation advice and fertilizer applications.
5. **`history_logs`**: Chronological event logs for rendering the farm history timeline.
6. **`reports`**: Tracks compiled PDF report filenames and matching paths.

---

## Environment Variables

Copy `.env.example` to a new `.env` file:
```bash
cp .env.example .env
```
Provide your API keys:
- `GEMINI_API_KEY`: Google Generative AI key for multimodal vision analysis and conversational advisory chat.
- `OPENWEATHER_API_KEY`: OpenWeather key to fetch real-time local conditions.

*Note: If API keys are left blank or omitted, the application runs on high-fidelity mock services designed to support hackathon demos.*

---

## Setup & Running Locally (Windows PowerShell)

1. **Navigate to the workspace**:
   ```powershell
   cd c:\Users\Lenovo\Downloads\Hackalytics
   ```

2. **Create a Python Virtual Environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install Dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **Run Database Initialization (Optional)**:
   *The database initializes automatically when launching the app, but you can trigger it manually via:*
   ```powershell
   python app/database/connection.py
   ```

5. **Run the Streamlit Application**:
   ```powershell
   streamlit run app/main.py
   ```

6. Open `http://localhost:8501` in your browser.

---

## Streamlit Cloud Deployment Instructions

1. **Upload your code** to a GitHub repository.
2. Go to [Streamlit Community Cloud](https://share.streamlit.io/) and click **New App**.
3. Select your repository, branch, and set the Main file path to `app/main.py`.
4. In the app settings, open the **Secrets** section and enter your API keys:
   ```toml
   GEMINI_API_KEY = "your_real_gemini_api_key"
   OPENWEATHER_API_KEY = "your_real_openweather_api_key"
   ```
5. Click **Deploy**. Streamlit Cloud will read `requirements.txt`, install dependencies, initialize `agritwin.db`, and run the app.
