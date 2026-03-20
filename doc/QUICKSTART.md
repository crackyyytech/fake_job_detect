# Quick Start Guide - Fake Job Detection System

Get up and running in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- 4GB RAM
- Internet connection

## Installation (5 Steps)

### Step 1: Download Project

```bash
# Clone or download the project
git clone https://github.com/yourusername/fake-job-detector.git
cd fake-job-detector
```

### Step 2: Run Setup Script

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

### Step 3: Download Dataset

1. Visit: https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction
2. Download `fake_job_postings.csv`
3. Place in `dataset/` folder

### Step 4: Train Model

```bash
# Activate virtual environment first
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

python train_model.py
```

Wait 2-5 minutes for training to complete.

### Step 5: Run Application

```bash
python run.py
```

Open browser: http://localhost:5000

## Usage

1. Paste a job description in the text box
2. Click "Scan for Scams"
3. View results:
   - Prediction (FAKE/REAL/SUSPICIOUS)
   - Fraud probability percentage
   - Risk level
   - Suspicious keywords

## Example Job Postings to Test

### Test 1: Legitimate Job
```
Software Engineer at Microsoft
Location: Seattle, WA
Salary: $120,000 - $150,000
Requirements: Bachelor's in CS, 5+ years Python
Benefits: Health insurance, 401k, PTO
```

### Test 2: Fake Job
```
Work from home! Earn $5000/week!
No experience needed!
Pay $99 registration fee to start
Contact: quickmoney@gmail.com
```

## Troubleshooting

### Model not found?
Run: `python train_model.py`

### Import errors?
Run: `pip install -r requirements.txt`

### Port 5000 in use?
Edit `backend/app.py`, change port to 5001

## Next Steps

- View dashboard: http://localhost:5000/dashboard
- Read full documentation: `PROJECT_DOCUMENTATION.md`
- Deploy to production: `DEPLOYMENT.md`

## Support

- Issues: GitHub Issues
- Documentation: See README.md
- Tests: Run `python test_system.py`

## Quick Commands

```bash
# Activate environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Train model
python train_model.py

# Run app
python run.py

# Run tests
python test_system.py

# Deactivate environment
deactivate
```

That's it! You're ready to detect fake jobs with AI! 🚀
