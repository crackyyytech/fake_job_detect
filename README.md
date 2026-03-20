# JobGuard AI — Fake Job Detection System

Real-time AI-powered detection of fraudulent job postings. Combines a trained ML model with a rule-based risk engine to flag scam indicators across salary anomalies, suspicious keywords, email domains, and company reputation.

## Features

- **Web UI** — paste or fill in a job posting and get an instant fraud probability score
- **Batch scan** — analyze up to 50 job postings at once
- **Dashboard** — analytics, daily activity charts, recent scan feed, CSV export
- **Browser extension** — auto-scans LinkedIn, Indeed, Glassdoor, Naukri, Monster, ZipRecruiter, Upwork, and Freelancer
- **REST API** — `/scan-job`, `/api/batch-scan`, `/api/analytics`, `/api/feedback`

## Quick Start

```bash
# 1. Clone and set up
git clone https://github.com/crackyyytech/fake_job_detect.git
cd fake_job_detect

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Train the model (requires dataset/fake_job_postings.csv)
python train_model.py

# 5. Start the server
python run.py
```

Open http://localhost:5000 in your browser.

## Browser Extension

1. Open Chrome → `chrome://extensions`
2. Enable **Developer mode**
3. Click **Load unpacked** → select the `extension/` folder

The extension auto-scans job pages and shows a risk banner at the bottom of the screen.

## API

| Endpoint | Method | Description |
|---|---|---|
| `/scan-job` | POST | Scan a single job posting |
| `/api/batch-scan` | POST | Scan up to 50 jobs |
| `/api/analytics` | GET | Dashboard analytics |
| `/api/scans` | GET | Recent scans (paginated) |
| `/api/feedback` | POST | Report a false positive/negative |
| `/api/export/csv` | GET | Export scans as CSV |
| `/api/health` | GET | Health check |

### Example

```bash
curl -X POST http://localhost:5000/scan-job \
  -H "Content-Type: application/json" \
  -d '{"title":"Data Entry Clerk","company":"Unknown LLC","description":"Earn $5000/week from home! No experience needed. Send your SSN to apply.","salary":"$5000/week"}'
```

## Project Structure

```
backend/        Flask API, ML prediction engine, risk engine, preprocessor
extension/      Chrome extension (content script, popup, background worker)
templates/      Jinja2 HTML templates (index, dashboard)
static/         CSS and JS assets
model/          Trained model and vectorizer (.pkl files)
dataset/        Training dataset (fake_job_postings.csv)
ml/ notebooks/  Jupyter training notebooks
```

## Environment Variables

Copy `.env.example` to `.env` and adjust as needed.

## License

See [LICENSE](LICENSE).
