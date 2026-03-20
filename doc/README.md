# Fake Job and Scam Detection System Using Machine Learning

## 🎯 Project Overview

An intelligent AI-powered web application that automatically detects fraudulent and scam job postings using Natural Language Processing and Machine Learning. The system analyzes job descriptions and classifies them as REAL, FAKE, or HIGH SCAM RISK with explainable predictions.

## 🚀 Features

- **Real-time Job Scam Detection** - Instant analysis of job postings
- **AI Prediction Engine** - Multiple ML models with 85-95% accuracy
- **Fraud Probability Score** - Visual risk meter (0-100%)
- **Suspicious Keyword Highlighting** - Identifies scam patterns
- **Interactive Dashboard** - Modern cybersecurity-style UI
- **Admin Analytics** - Statistics and charts with Chart.js
- **Explainable AI** - Confidence scores and keyword heatmaps
- **Responsive Design** - Works on all devices

## 🛠️ Tech Stack

### Frontend
- HTML5, CSS3, JavaScript
- Bootstrap 5
- Chart.js

### Backend
- Python 3.8+
- Flask Framework

### Machine Learning
- Scikit-learn
- Pandas, NumPy
- NLTK
- TF-IDF Vectorization

### Database
- SQLite

## 📁 Project Structure

```
fake-job-detector/
├── dataset/
│   └── fake_job_postings.csv
├── model/
│   ├── model.pkl
│   └── vectorizer.pkl
├── notebooks/
│   └── training.ipynb
├── backend/
│   ├── app.py
│   ├── predict.py
│   └── preprocess.py
├── templates/
│   ├── index.html
│   └── dashboard.html
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── main.js
│   └── images/
├── database/
│   └── database.db
└── README.md
```

## 📊 Dataset

Using Kaggle's **Fake Job Postings Dataset** with fields:
- title, location, department
- salary_range, company_profile
- description, requirements, benefits
- fraudulent (0 or 1)

## 🧠 Machine Learning Models

Trained and compared:
- Logistic Regression
- Naive Bayes
- Random Forest
- Support Vector Machine

Best model selected based on Accuracy, Precision, Recall, and F1 Score.

## 🔍 Detection Features

### Scam Pattern Detection
- "earn money fast"
- "no experience needed"
- "pay registration fee"
- "work from home high salary"
- Suspicious email domains
- Unrealistic salary offers

### Risk Levels
- **0-30%**: Safe
- **30-60%**: Suspicious
- **60-100%**: High Scam Risk

## 🚀 Installation

### Prerequisites
```bash
Python 3.8+
pip
```

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/fake-job-detector.git
cd fake-job-detector
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Download NLTK data:
```bash
python -c "import nltk; nltk.download('stopwords'); nltk.download('punkt'); nltk.download('wordnet')"
```

5. Train the model (if not already trained):
```bash
jupyter notebook notebooks/training.ipynb
```

6. Run the application:
```bash
python backend/app.py
```

7. Open browser:
```
http://localhost:5000
```

## 📖 Usage

1. **Paste Job Description** - Copy and paste job posting text
2. **Upload File** - Upload job description file (.txt)
3. **Click Scan** - Analyze the job posting
4. **View Results** - See fraud probability, risk level, and suspicious keywords
5. **Admin Dashboard** - View statistics and analytics

## 🎯 Expected Accuracy

Target model accuracy: **85% - 95%**

## 📈 System Architecture

```
User Input
    ↓
Text Preprocessing
    ↓
Feature Extraction (TF-IDF)
    ↓
Machine Learning Model
    ↓
Prediction Engine
    ↓
Fraud Score
    ↓
Result Dashboard
```

## 🌐 Deployment

Deploy on:
- GitHub Pages (Frontend)
- Render / Railway (Backend)
- PythonAnywhere
- Heroku

## 👨‍💻 Author

**Your Name**
- Final Year CSE Project
- Machine Learning Portfolio

## 📄 License

MIT License

## 🙏 Acknowledgments

- Kaggle for the Fake Job Postings Dataset
- Scikit-learn community
- Flask framework

## 📞 Contact

For questions or support, contact: [your-email@example.com]

---

**⭐ Star this repository if you find it helpful!**
