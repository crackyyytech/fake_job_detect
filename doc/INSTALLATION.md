# Installation Guide - Fake Job Detection System

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.8 or higher
- pip (Python package manager)
- Git (optional, for cloning)
- 4GB RAM minimum
- 2GB free disk space

## Step-by-Step Installation

### 1. Clone or Download the Project

```bash
# Option 1: Clone with Git
git clone https://github.com/yourusername/fake-job-detector.git
cd fake-job-detector

# Option 2: Download ZIP and extract
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download NLTK Data

```bash
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt'); nltk.download('wordnet')"
```

### 5. Download Dataset

1. Go to Kaggle: https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction
2. Download `fake_job_postings.csv`
3. Create a `dataset` folder in the project root
4. Place the CSV file in `dataset/fake_job_postings.csv`

### 6. Train the Machine Learning Model

```bash
# Open Jupyter Notebook
jupyter notebook notebooks/training.ipynb

# Run all cells in the notebook
# This will train the model and save it to model/model.pkl
```

Alternatively, you can run the training script:

```bash
python -c "exec(open('notebooks/training.ipynb').read())"
```

### 7. Verify Model Files

Check that these files exist:
- `model/model.pkl`
- `model/vectorizer.pkl`
- `model/model_info.json`

### 8. Run the Application

```bash
python backend/app.py
```

### 9. Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

## Troubleshooting

### Issue: Module not found

```bash
pip install --upgrade -r requirements.txt
```

### Issue: NLTK data not found

```bash
python -c "import nltk; nltk.download('all')"
```

### Issue: Model not loading

Make sure you've completed step 6 (training the model).

### Issue: Port 5000 already in use

Edit `backend/app.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Issue: Database error

Delete `database/database.db` and restart the application.

## Verification

To verify the installation:

1. Check Python version:
```bash
python --version
```

2. Check installed packages:
```bash
pip list
```

3. Test model loading:
```bash
python -c "from backend.predict import detector; print('Model loaded:', detector.model_loaded)"
```

## Next Steps

1. Visit http://localhost:5000
2. Paste a job description
3. Click "Scan for Scams"
4. View the results

## Support

If you encounter any issues:
1. Check the error message carefully
2. Ensure all dependencies are installed
3. Verify the dataset is in the correct location
4. Make sure the model is trained

## System Requirements

- Operating System: Windows 10/11, macOS 10.14+, Linux
- Python: 3.8 or higher
- RAM: 4GB minimum (8GB recommended)
- Disk Space: 2GB free space
- Internet: Required for initial setup

## Optional: GPU Support

For faster training (optional):

```bash
pip install tensorflow-gpu
```

Note: Requires CUDA-compatible GPU and drivers.

## Development Mode

To run in development mode with auto-reload:

```bash
export FLASK_ENV=development  # Linux/Mac
set FLASK_ENV=development     # Windows
python backend/app.py
```

## Production Deployment

For production deployment, see `DEPLOYMENT.md`.
