"""
Standalone Model Training Script
Alternative to Jupyter Notebook for training the ML model
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import os
import sys

# Add backend to path
sys.path.insert(0, 'backend')
from preprocess import preprocessor

def train_models():
    print("=" * 60)
    print("🤖 Training Fake Job Detection Models")
    print("=" * 60)
    
    # Load dataset
    print("\n1. Loading dataset...")
    try:
        df = pd.read_csv('dataset/fake_job_postings.csv')
        print(f"   ✓ Loaded {len(df)} job postings")
    except FileNotFoundError:
        print("   ❌ Dataset not found!")
        print("   Download from: https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction")
        return False
    
    # Preprocess
    print("\n2. Preprocessing text...")
    text_columns = ['title', 'location', 'department', 'salary_range',
                   'company_profile', 'description', 'requirements', 'benefits']
    
    for col in text_columns:
        df[col] = df[col].fillna('')
    
    df['combined_text'] = df[text_columns].apply(lambda x: ' '.join(x), axis=1)
    df['cleaned_text'] = df['combined_text'].apply(preprocessor.preprocess)
    print("   ✓ Text preprocessing completed")

    # Split data
    print("\n3. Splitting data...")
    X = df['cleaned_text']
    y = df['fraudulent']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"   Training: {len(X_train)}, Testing: {len(X_test)}")
    
    # Vectorize
    print("\n4. TF-IDF vectorization...")
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    print(f"   ✓ Feature matrix shape: {X_train_tfidf.shape}")
    
    # Train models
    print("\n5. Training models...")
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Naive Bayes': MultinomialNB(),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
    }
    
    results = {}
    for name, model in models.items():
        print(f"\n   Training {name}...")
        model.fit(X_train_tfidf, y_train)
        y_pred = model.predict(X_test_tfidf)
        
        results[name] = {
            'model': model,
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1_score': f1_score(y_test, y_pred)
        }
        
        print(f"   Accuracy: {results[name]['accuracy']:.4f}")
        print(f"   F1 Score: {results[name]['f1_score']:.4f}")
    
    # Select best model
    best_model_name = max(results, key=lambda x: results[x]['f1_score'])
    best_model = results[best_model_name]['model']
    
    print(f"\n6. Best Model: {best_model_name}")
    print(f"   Accuracy: {results[best_model_name]['accuracy']:.4f}")
    
    # Save model
    print("\n7. Saving model...")
    os.makedirs('model', exist_ok=True)
    joblib.dump(best_model, 'model/model.pkl')
    joblib.dump(vectorizer, 'model/vectorizer.pkl')

    # Save model info for dashboard
    import json
    from datetime import datetime
    model_info = {
        'model_name': best_model_name,
        'model_class': type(best_model).__name__,
        'accuracy': round(results[best_model_name]['accuracy'], 4),
        'precision': round(results[best_model_name]['precision'], 4),
        'recall': round(results[best_model_name]['recall'], 4),
        'f1_score': round(results[best_model_name]['f1_score'], 4),
        'trained_at': datetime.now().isoformat(),
        'training_samples': len(X_train),
        'test_samples': len(X_test),
    }
    with open('model/model_info.json', 'w') as f:
        json.dump(model_info, f, indent=2)
    print("   ✓ Model saved successfully")
    
    print("\n" + "=" * 60)
    print("✅ Training completed successfully!")
    print("=" * 60)
    return True

if __name__ == '__main__':
    train_models()
