# JobGuard AI

JobGuard AI is a fake-job detection system that combines machine learning, rule-based risk scoring, a Flask API, a browser extension, and analytics dashboards to help identify suspicious job postings.

## Why It Matters

Online job scams often use unrealistic salaries, vague company details, suspicious contact methods, and pressure tactics. This project turns those signals into a practical risk score that can be used from a web UI, API, or browser extension.

## Features

- Single job-posting scan with fraud probability and risk explanation
- Batch scan for up to 50 job listings
- Analytics dashboard with recent scans, daily activity, and CSV export
- Chrome extension support for job boards including LinkedIn, Indeed, Glassdoor, Naukri, Monster, ZipRecruiter, Upwork, and Freelancer
- Feedback endpoint for false-positive and false-negative collection
- REST API with health, scan, analytics, pagination, and export endpoints

## Tech Stack

| Area | Tools |
| --- | --- |
| Backend | Python, Flask, Flask-CORS, Flask-Limiter |
| ML/NLP | scikit-learn, pandas, NumPy, NLTK, joblib |
| Frontend | Jinja templates, static CSS/JS |
| Extension | Chrome extension scripts |
| Deployment | Gunicorn-compatible Flask app |

## Architecture

```text
Browser extension / Web UI / API client
  -> Flask API
  -> Text preprocessing
  -> ML classifier + rule-based risk engine
  -> Risk score, explanation, analytics storage
```

## Quick Start

```bash
git clone https://github.com/crackyyytech/fake_job_detect.git
cd fake_job_detect
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python train_model.py
python run.py
```

For macOS/Linux, activate the environment with `source venv/bin/activate`.

Open `http://localhost:5000`.

## Browser Extension

1. Open Chrome and go to `chrome://extensions`.
2. Enable Developer mode.
3. Select Load unpacked.
4. Choose the `extension/` directory.

## API Reference

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/scan-job` | Scan one job posting |
| POST | `/api/batch-scan` | Scan multiple postings |
| GET | `/api/analytics` | Dashboard analytics |
| GET | `/api/scans` | Paginated recent scans |
| POST | `/api/feedback` | Submit correction feedback |
| GET | `/api/export/csv` | Export scan data |
| GET | `/api/health` | Health check |

## Example Request

```bash
curl -X POST http://localhost:5000/scan-job ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Data Entry Clerk\",\"company\":\"Unknown LLC\",\"description\":\"Earn $5000/week from home. No experience needed.\",\"salary\":\"$5000/week\"}"
```

## Recruiter Review Checklist

- The project demonstrates ML/NLP, backend API design, browser automation, and risk explanation.
- A strong next polish step is adding screenshots, a short demo GIF, and a small test suite.
- Keep model files and datasets documented so reviewers can reproduce training.

## Roadmap

- Add automated tests for the scan API and feedback API
- Add screenshots for the web UI and extension banner
- Add a model-card section describing training data and limitations
- Add CI for linting and smoke tests

## License

See [LICENSE](LICENSE).
