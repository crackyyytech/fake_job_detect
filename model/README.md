# Model Directory

This directory contains the trained machine learning models and vectorizers.

## Files

After training, this directory will contain:

1. `model.pkl` - Trained ML model (Logistic Regression, Random Forest, etc.)
2. `vectorizer.pkl` - TF-IDF vectorizer for text transformation
3. `model_info.json` - Model metadata and performance metrics

## Training

To train the model:

```bash
jupyter notebook ../notebooks/training.ipynb
```

Run all cells in the notebook. The training process will:
1. Load and preprocess the dataset
2. Train multiple ML models
3. Compare their performance
4. Select the best model
5. Save the model and vectorizer to this directory

## Model Performance

Expected performance metrics:
- Accuracy: 85-95%
- Precision: 80-90%
- Recall: 70-85%
- F1 Score: 75-88%

## Model Types

The training notebook compares:
1. Logistic Regression
2. Naive Bayes
3. Random Forest
4. Support Vector Machine (SVM)

The best performing model is automatically selected and saved.

## File Sizes

- model.pkl: ~5-50 MB (depends on model type)
- vectorizer.pkl: ~10-30 MB
- model_info.json: <1 KB

## Loading Models

Models are automatically loaded by the Flask application:

```python
from backend.predict import detector
result = detector.predict("job description text")
```

## Retraining

To retrain the model:
1. Update the dataset
2. Run the training notebook
3. New models will overwrite existing ones
4. Restart the Flask application

## Model Versioning

For production, consider:
- Version control for models
- A/B testing different models
- Model performance monitoring
- Regular retraining schedule

## Backup

Always backup your trained models:

```bash
cp model.pkl model_backup_$(date +%Y%m%d).pkl
cp vectorizer.pkl vectorizer_backup_$(date +%Y%m%d).pkl
```

## Requirements

- scikit-learn >= 1.3.0
- joblib >= 1.3.2
- numpy >= 1.24.3
- pandas >= 2.0.3

## Troubleshooting

If model fails to load:
1. Check file exists
2. Verify file is not corrupted
3. Ensure scikit-learn version matches
4. Retrain if necessary

## Security

- Do not commit large model files to Git
- Use Git LFS for version control
- Store models securely in production
- Validate model inputs

## Performance

Model inference time:
- Single prediction: <100ms
- Batch predictions: ~1-2s per 100 samples

## Updates

Update models when:
- New data is available
- Performance degrades
- New scam patterns emerge
- Better algorithms are available
