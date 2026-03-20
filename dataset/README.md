# Dataset Information

## Fake Job Postings Dataset

### Source
Kaggle: https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction

### Description
This dataset contains 18,000 job postings with various features and a binary classification label indicating whether the job posting is fraudulent or legitimate.

### Download Instructions

1. Visit the Kaggle dataset page
2. Sign in to your Kaggle account (create one if needed)
3. Click "Download" button
4. Extract the ZIP file
5. Place `fake_job_postings.csv` in this folder

### Dataset Features

| Column | Description | Type |
|--------|-------------|------|
| job_id | Unique identifier | Integer |
| title | Job title | Text |
| location | Job location | Text |
| department | Department | Text |
| salary_range | Salary information | Text |
| company_profile | Company description | Text |
| description | Job description | Text |
| requirements | Job requirements | Text |
| benefits | Job benefits | Text |
| telecommuting | Remote work flag | Binary |
| has_company_logo | Company logo flag | Binary |
| has_questions | Screening questions flag | Binary |
| employment_type | Full-time, Part-time, etc. | Text |
| required_experience | Experience level | Text |
| required_education | Education level | Text |
| industry | Industry sector | Text |
| function | Job function | Text |
| fraudulent | Target variable (0=Real, 1=Fake) | Binary |

### Statistics

- Total Records: ~18,000
- Fraudulent Jobs: ~800 (4.5%)
- Real Jobs: ~17,200 (95.5%)
- Missing Values: Various columns have missing data

### Class Distribution

The dataset is imbalanced:
- Real Jobs: 95.5%
- Fake Jobs: 4.5%

This imbalance is handled during model training using appropriate techniques.

### Data Quality

- Some text fields contain HTML tags
- Email addresses and URLs are present
- Missing values in several columns
- Text length varies significantly

All these issues are handled in the preprocessing pipeline.

### Usage

This dataset is used to train machine learning models to detect fraudulent job postings based on textual and categorical features.

### Citation

If you use this dataset, please cite:
```
Fake Job Postings Dataset
Source: Kaggle
URL: https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction
```

### License

Please refer to the Kaggle dataset page for license information.

### Alternative Datasets

If you cannot access this dataset, you can use:
1. Create synthetic data for testing
2. Use similar job posting datasets from other sources
3. Collect your own data from job boards

### File Size

Approximately 5-10 MB compressed, 20-30 MB uncompressed.

### Format

CSV (Comma-Separated Values) with UTF-8 encoding.
