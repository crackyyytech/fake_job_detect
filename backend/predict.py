"""
Prediction Engine Module — Upgraded
Handles ML model predictions, fraud scoring, batch analysis, and explainability.
"""

import os
import joblib
import numpy as np
from preprocess import preprocessor
from risk_engine import compute_risk


class FraudDetector:
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.model_loaded = False
        self.model_name = "Unknown"
        self.load_model()

    def load_model(self):
        try:
            model_path = os.path.join('model', 'model.pkl')
            vectorizer_path = os.path.join('model', 'vectorizer.pkl')
            info_path = os.path.join('model', 'model_info.json')

            if os.path.exists(model_path) and os.path.exists(vectorizer_path):
                self.model = joblib.load(model_path)
                self.vectorizer = joblib.load(vectorizer_path)
                self.model_loaded = True
                self.model_name = type(self.model).__name__

                if os.path.exists(info_path):
                    import json
                    with open(info_path) as f:
                        info = json.load(f)
                    self.model_name = info.get('model_name', self.model_name)

                print(f"[OK] Model loaded: {self.model_name}")
            else:
                print("[WARN] Model files not found. Run train_model.py first.")
                self.model_loaded = False
        except Exception as e:
            print(f"[ERR] Error loading model: {e}")
            self.model_loaded = False

    def _ml_score(self, text):
        """Return (prediction_int, fraud_probability_pct, confidence_pct, probabilities)."""
        if not self.model_loaded:
            return 0, 0.0, 0.0, [1.0, 0.0]

        cleaned = preprocessor.preprocess(text)
        features = self.vectorizer.transform([cleaned])
        prediction = int(self.model.predict(features)[0])

        if hasattr(self.model, 'predict_proba'):
            probs = self.model.predict_proba(features)[0].tolist()
            fraud_pct = probs[1] * 100.0
            confidence_pct = max(probs) * 100.0
        else:
            fraud_pct = float(prediction) * 100.0
            confidence_pct = 100.0
            probs = [1.0 - float(prediction), float(prediction)]

        return prediction, fraud_pct, confidence_pct, probs

    def predict(self, job_text):
        """Legacy single-text predict (backwards compatible)."""
        if not self.model_loaded:
            return {
                'error': 'Model not loaded. Run train_model.py first.',
                'prediction': 'UNKNOWN', 'probability': 0, 'risk_level': 'UNKNOWN'
            }
        try:
            _, fraud_pct, confidence_pct, _ = self._ml_score(job_text)
            scam_patterns = preprocessor.detect_scam_patterns(job_text)

            if scam_patterns:
                fraud_pct = min(fraud_pct + len(scam_patterns) * 4, 100)

            risk_level = self.get_risk_level(fraud_pct)
            if fraud_pct >= 60:
                label = 'FAKE JOB'
            elif fraud_pct >= 30:
                label = 'SUSPICIOUS'
            else:
                label = 'REAL JOB'

            return {
                'prediction': label,
                'probability': round(fraud_pct, 2),
                'risk_level': risk_level,
                'suspicious_keywords': scam_patterns,
                'confidence': round(confidence_pct, 2),
            }
        except Exception as e:
            return {'error': f'Prediction error: {e}', 'prediction': 'ERROR',
                    'probability': 0, 'risk_level': 'UNKNOWN'}

    def get_risk_level(self, probability):
        if probability < 30:
            return 'SAFE'
        elif probability < 60:
            return 'SUSPICIOUS'
        else:
            return 'HIGH SCAM RISK'

    def analyze_job_posting(self, job_data):
        """Comprehensive analysis from structured job_data dict."""
        fields = ['title', 'location', 'department', 'salary_range',
                  'company_profile', 'description', 'requirements', 'benefits']
        combined = ' '.join(str(job_data.get(f, '') or '') for f in fields)
        result = self.predict(combined)
        result['has_suspicious_email'] = preprocessor.check_suspicious_email(combined)
        result['text_length'] = len(combined)
        result['has_salary'] = bool(job_data.get('salary_range'))
        result['has_company_logo'] = bool(job_data.get('has_company_logo'))
        return result

    def scan_job(self, payload):
        """
        Full scan: ML + risk engine + highlighting.
        Used by /scan-job endpoint and browser extension.
        """
        title = str(payload.get('title') or '').strip()
        company = str(payload.get('company') or '').strip()
        description = str(payload.get('description') or '').strip()
        salary = str(payload.get('salary') or '').strip()

        combined = ' '.join(x for x in [title, company, salary, description] if x)

        if not self.model_loaded:
            # Rule-only fallback when model not loaded
            scam_patterns = preprocessor.detect_scam_patterns(combined)
            rule_score = min(len(scam_patterns) * 12.0, 85.0)
            risk_level = self.get_risk_level(rule_score)
            label = 'FAKE JOB' if rule_score >= 60 else ('SUSPICIOUS JOB' if rule_score >= 30 else 'REAL JOB')
            from risk_engine import highlight_phrases
            return {
                'prediction': label,
                'fraud_probability': round(rule_score / 100.0, 2),
                'risk_level': risk_level,
                'suspicious_keywords': scam_patterns,
                'highlighted_description_html': highlight_phrases(description or combined, scam_patterns),
                'signals': {'note': 'Rule-only mode (model not loaded)'},
                'ml_probability': 0.0,
                'confidence': 0.0,
                'model_name': 'rule-only',
            }

        try:
            _, ml_pct, confidence_pct, _ = self._ml_score(combined)

            risk = compute_risk(
                ml_probability_pct=ml_pct,
                title=title,
                company=company,
                description=description,
                salary=salary,
                preprocessor=preprocessor,
            )

            adjusted = risk.adjusted_probability_pct
            risk_level = self.get_risk_level(adjusted)

            if adjusted >= 60:
                label = 'FAKE JOB'
            elif adjusted >= 30:
                label = 'SUSPICIOUS JOB'
            else:
                label = 'REAL JOB'

            keywords = list(dict.fromkeys(risk.suspicious_keywords or []))

            return {
                'prediction': label,
                'fraud_probability': round(adjusted / 100.0, 2),
                'risk_level': risk_level,
                'suspicious_keywords': keywords,
                'highlighted_description_html': risk.highlighted_description_html,
                'signals': risk.signals,
                'ml_probability': round(ml_pct / 100.0, 2),
                'confidence': round(confidence_pct, 2),
                'model_name': self.model_name,
            }
        except Exception as e:
            return {'error': f'Scan error: {e}', 'prediction': 'ERROR',
                    'fraud_probability': 0.0, 'risk_level': 'UNKNOWN',
                    'suspicious_keywords': []}

    def batch_scan(self, jobs):
        """
        Scan a list of job dicts. Returns list of results with index.
        """
        results = []
        for i, job in enumerate(jobs):
            try:
                r = self.scan_job(job)
                r['index'] = i
                results.append(r)
            except Exception as e:
                results.append({'index': i, 'error': str(e), 'prediction': 'ERROR'})
        return results

    def get_explanation(self, result):
        """Human-readable explanation of prediction."""
        parts = []
        pred = result.get('prediction', '')
        prob = result.get('probability') or result.get('fraud_probability', 0)
        if isinstance(prob, float) and prob <= 1.0:
            prob = prob * 100

        if 'FAKE' in pred:
            parts.append(f"⚠️ HIGH RISK: This posting shows strong fraud indicators ({prob:.0f}% probability).")
        elif 'SUSPICIOUS' in pred:
            parts.append(f"⚡ CAUTION: This posting has suspicious characteristics ({prob:.0f}% probability).")
        else:
            parts.append(f"✓ LIKELY SAFE: This posting appears legitimate ({prob:.0f}% fraud probability).")

        kws = result.get('suspicious_keywords', [])
        if kws:
            parts.append(f"Detected {len(kws)} suspicious phrase(s): {', '.join(kws[:4])}.")

        signals = result.get('signals', {})
        if signals.get('email_domain_risk', {}).get('risk', 0) > 0.3:
            parts.append("Uses suspicious email domain.")
        if signals.get('salary_outlier', {}).get('risk', 0) > 0.3:
            parts.append("Salary claim appears unrealistic.")
        if signals.get('company_reputation', {}).get('trusted'):
            parts.append("Company matches a known trusted employer.")
        if not result.get('has_salary') and 'has_salary' in result:
            parts.append("No salary information provided.")

        return ' '.join(parts)


# Global singleton
detector = FraudDetector()



