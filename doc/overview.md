# JobGuard AI — Project Overview

## What It Is

A full-stack AI-powered platform that detects fraudulent job postings using machine learning, NLP, and a multi-signal risk engine. It includes a Flask web app, admin dashboard, REST API, and a Chrome browser extension.

---

## Architecture

```
User → Browser Extension (content.js)
     → Flask API (backend/app.py)
          → FraudDetector (predict.py)
               → TextPreprocessor (preprocess.py)  [NLP + TF-IDF]
               → RiskEngine (risk_engine.py)        [5-signal scoring]
          → SQLite DB (database/database.db)
     → Web UI (templates/ + static/)
     → Admin Dashboard (templates/dashboard.html)
```

---

## Stack

| Layer | Tech |
|---|---|
| Backend | Python 3, Flask 2.3, SQLite |
| ML | scikit-learn, NLTK, TF-IDF |
| Frontend | Bootstrap 5, vanilla JS |
| Extension | Chrome Manifest V3 |
| Deployment | Gunicorn, python-dotenv |

---

## ML Pipeline

- **Dataset:** `dataset/fake_job_postings.csv` (Kaggle — real/fake job postings)
- **Preprocessing:** NLTK tokenization, lemmatization, stopword removal
- **Vectorization:** TF-IDF (5000 features, 1–2 ngrams)
- **Models trained:** Logistic Regression, Naive Bayes, Random Forest — best F1 wins
- **Artifacts:** `model/model.pkl` + `model/vectorizer.pkl`
- **Training:** `train_model.py` (standalone) or `notebooks/training.ipynb`

---

## Risk Engine (`backend/risk_engine.py`)

Five weighted signals combined with the ML base score:

| Signal | Description |
|---|---|
| Keyword Anomaly | 70+ scam phrase patterns |
| Salary Outlier | Parses salary text, flags unrealistic claims |
| Email Domain Risk | Free/throwaway/high-risk TLD detection |
| Company Reputation | Heuristic name/domain scoring |
| Text Style Anomaly | Excessive caps, exclamations, money symbols |

Trusted company bypass (Google, Microsoft, Amazon, etc.) reduces false positives by 15 points.

**Scoring thresholds:**
- `< 30%` → REAL JOB / SAFE
- `30–60%` → SUSPICIOUS JOB
- `≥ 60%` → FAKE JOB / HIGH SCAM RISK

---

## API Endpoints (`backend/app.py`)

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Web UI |
| `/dashboard` | GET | Admin dashboard |
| `/scan-job` | POST | Primary scan (extension-friendly) |
| `/api/scan-job` | POST | Alias for above |
| `/api/predict` | POST | Legacy text-only predict |
| `/api/analyze` | POST | Structured field analysis |
| `/api/batch-scan` | POST | Up to 50 jobs at once |
| `/api/statistics` | GET | Scan counts and averages |
| `/api/analytics` | GET | Daily activity + risk distribution |
| `/api/scans` | GET | Recent scans feed (filterable) |
| `/api/export/csv` | GET | CSV export |
| `/api/keywords/top` | GET | Top suspicious keywords |
| `/api/model/info` | GET | Model metadata |
| `/api/health` | GET | Health check |

Rate limiting (Flask-Limiter), CORS, and structured logging are configured via `.env`.

---

## Database (`database/database.db`)

SQLite with a single `scans` table. Auto-migrates on startup to add new columns without data loss.

**Stored fields:** id, timestamp, source, url, title, company, salary, description, prediction, risk_level, probability, fraud_probability, suspicious_keywords (JSON), signals_json, highlighted_html

---

## Browser Extension (`extension/`)

- **Manifest V3**, version 2.0.0
- **Supported sites:** LinkedIn, Indeed, Glassdoor, Naukri, Monster, ZipRecruiter
- Site-specific DOM extractors for title, company, salary, description
- Injects a fixed bottom banner — color-coded red/yellow/green verdict
- Details modal: signal breakdown, keyword tags, highlighted description text
- SPA navigation detection via URL polling + MutationObserver
- Popup (`popup.html/js`): last scan result, signal mini-bars, API URL setting

---

## Web UI (`templates/` + `static/`)

- Bootstrap 5 + Font Awesome
- Three scan modes: paste text, structured fields, batch scan (up to 50)
- Results: fraud probability meter, 5 signal cards, keyword tags, highlighted description, confidence score, model name
- Admin dashboard: daily scan activity chart, risk distribution, fraud rate, high-risk alerts feed

---

## Project Structure

```
├── backend/
│   ├── app.py            # Flask app, routes, DB logic
│   ├── predict.py        # FraudDetector class
│   ├── preprocess.py     # TextPreprocessor (NLP)
│   └── risk_engine.py    # 5-signal risk scoring + highlighting
├── extension/
│   ├── manifest.json     # Chrome MV3 config
│   ├── content.js        # Page scanner + banner injection
│   ├── background.js     # Service worker (API relay)
│   ├── popup.html/js/css # Extension popup UI
│   └── style.css         # Banner + modal styles
├── templates/
│   ├── index.html        # Main web UI
│   └── dashboard.html    # Admin dashboard
├── static/
│   ├── css/style.css
│   └── js/main.js
├── model/
│   ├── model.pkl         # Trained classifier
│   └── vectorizer.pkl    # TF-IDF vectorizer
├── dataset/
│   └── fake_job_postings.csv
├── database/
│   └── database.db       # SQLite store
├── train_model.py        # Standalone model training
├── run.py                # App entry point
├── requirements.txt
├── setup.sh / setup.bat
└── .env.example
```

---

## Key Entry Points

- **Start server:** `python run.py` (dev) or `gunicorn backend.app:app` (prod)
- **Train model:** `python train_model.py`
- **Load extension:** Chrome → Extensions → Load unpacked → `extension/`
- **Run tests:** `python test_api.py` / `python test_system.py`
- **Config:** copy `.env.example` → `.env`, set `CORS_ORIGINS`, `RATE_LIMIT_DEFAULT`, etc.
