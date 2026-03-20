"""
Text Preprocessing Module
Handles NLP preprocessing for job descriptions
"""

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from urllib.parse import urlparse

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)


class TextPreprocessor:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        self.scam_keywords = [
            'earn money fast', 'quick money', 'easy money',
            'no experience needed', 'no experience required',
            'registration fee', 'pay fee', 'upfront payment',
            'work from home', 'work at home',
            'guaranteed income', 'unlimited earning',
            'act now', 'limited time', 'urgent',
            'wire transfer', 'western union', 'moneygram',
            'personal information', 'bank account',
            'too good to be true', 'risk free',
            'make money online', 'get rich quick',
            'be your own boss', 'financial freedom',
            'passive income', 'residual income',
            'multi level marketing', 'mlm', 'pyramid',
            'investment required', 'starter kit',
            'no interview', 'immediate hire',
            'earn from home', 'online job',
            'data entry', 'copy paste job',
            'mystery shopper', 'secret shopper',
            'advance fee', 'processing charge',
            'send money', 'money transfer',
            'lottery winner', 'you have been selected',
            'confidential opportunity', 'exclusive offer',
        ]
        self.suspicious_domains = [
            'gmail.com', 'yahoo.com', 'hotmail.com',
            'outlook.com', 'aol.com', 'mail.com',
            'ymail.com', 'live.com', 'msn.com',
            'icloud.com', 'protonmail.com', 'zoho.com',
        ]
        self.high_risk_tlds = {
            'xyz', 'top', 'icu', 'cyou', 'bond', 'click',
            'cam', 'cc', 'tk', 'pw', 'gq', 'ml', 'cf', 'ga',
            'work', 'jobs', 'career', 'online', 'site', 'website',
        }
        self.extra_scam_phrases = [
            'telegram', 'whatsapp', 'signal',
            'processing fee', 'security deposit', 'refundable',
            'background check fee', 'training fee',
            'send your ssn', 'send your passport', 'id card',
            'gift card', 'crypto', 'bitcoin', 'usdt', 'ethereum',
            'immediate start', 'start today', 'hiring immediately',
            'no qualification', 'no degree required',
            'earn per click', 'paid surveys', 'watch videos earn',
            'typing job', 'form filling', 'captcha solving',
            'referral bonus', 'recruit others', 'downline',
            'weekly payout', 'daily payout', 'instant payment',
            'no background check', 'criminal record ok',
        ]
        self.trusted_company_patterns = [
            r'\b(google|microsoft|amazon|apple|meta|netflix|tesla|ibm|oracle|sap)\b',
            r'\b(deloitte|accenture|mckinsey|pwc|kpmg|ey|bain|bcg)\b',
            r'\b(jpmorgan|goldman|morgan stanley|citibank|wells fargo|hsbc)\b',
        ]

    def clean_text(self, text):
        if not text or not isinstance(text, str):
            return ""
        text = text.lower()
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        text = re.sub(r'\S+@\S+', '', text)
        text = re.sub(r'<.*?>', '', text)
        text = re.sub(r'\d+', '', text)
        text = text.translate(str.maketrans('', '', string.punctuation))
        text = ' '.join(text.split())
        return text

    def tokenize_and_lemmatize(self, text):
        tokens = word_tokenize(text)
        tokens = [
            self.lemmatizer.lemmatize(token)
            for token in tokens
            if token not in self.stop_words and len(token) > 2
        ]
        return ' '.join(tokens)

    def preprocess(self, text):
        text = self.clean_text(text)
        text = self.tokenize_and_lemmatize(text)
        return text

    def detect_scam_patterns(self, text):
        if not text or not isinstance(text, str):
            return []
        text_lower = text.lower()
        detected = []
        for keyword in self.scam_keywords:
            if keyword in text_lower:
                detected.append(keyword)
        for phrase in self.extra_scam_phrases:
            if phrase in text_lower and phrase not in detected:
                detected.append(phrase)
        return list(dict.fromkeys(detected))

    def is_trusted_company(self, company_name):
        if not company_name:
            return False
        name_lower = company_name.lower()
        for pattern in self.trusted_company_patterns:
            if re.search(pattern, name_lower):
                return True
        return False

    def get_text_stats(self, text):
        if not text or not isinstance(text, str):
            return {}
        money_pat = re.compile(r'[$\u20b9\u20ac\xa3]')
        url_pat = re.compile(r'https?://\S+|www\.\S+')
        email_pat = re.compile(r'[\w.+\-]+@[\w\-]+\.[\w.\-]+')
        phone_pat = re.compile(r'\b\d{10,}\b')
        return {
            'length': len(text),
            'word_count': len(text.split()),
            'exclamation_count': text.count('!'),
            'question_count': text.count('?'),
            'caps_ratio': sum(1 for c in text if c.isupper()) / max(len(text), 1),
            'money_symbols': len(money_pat.findall(text)),
            'url_count': len(url_pat.findall(text)),
            'email_count': len(email_pat.findall(text)),
            'phone_count': len(phone_pat.findall(text)),
        }

    def check_suspicious_email(self, text):
        if not text or not isinstance(text, str):
            return False
        text_lower = text.lower()
        for domain in self.suspicious_domains:
            if domain in text_lower:
                return True
        return False

    def extract_features(self, job_data):
        return {
            'has_company_logo': job_data.get('has_company_logo', 0),
            'has_questions': job_data.get('has_questions', 0),
            'telecommuting': job_data.get('telecommuting', 0),
            'has_salary': 1 if job_data.get('salary_range') else 0,
            'has_requirements': 1 if job_data.get('requirements') else 0,
            'has_benefits': 1 if job_data.get('benefits') else 0,
            'description_length': len(job_data.get('description', '')),
            'suspicious_email': 1 if self.check_suspicious_email(
                job_data.get('description', '') + ' ' + job_data.get('company_profile', '')
            ) else 0,
        }

    def extract_emails(self, text):
        if not text or not isinstance(text, str):
            return []
        pat = re.compile(r'[\w.\+\-]+@[\w\-]+\.[\w.\-]+')
        emails = pat.findall(text.lower())
        seen = set()
        out = []
        for e in emails:
            if e not in seen:
                seen.add(e)
                out.append(e)
        return out

    def score_email_domain_risk(self, emails, company_name=""):
        if not emails:
            return 0.0, [], []
        company_token = ""
        if isinstance(company_name, str) and company_name.strip():
            company_token = re.sub(r'[^a-z0-9]+', '', company_name.lower())
        reasons = []
        risky_domains = []
        risk = 0.0
        for email in emails:
            domain = email.split('@', 1)[-1].strip('.')
            if not domain:
                continue
            tld = domain.split('.')[-1]
            if domain in self.suspicious_domains:
                risk += 0.35
                reasons.append(f"Uses free email domain: {domain}")
                risky_domains.append(domain)
            if tld in self.high_risk_tlds:
                risk += 0.25
                reasons.append(f"Uses high-risk email TLD: .{tld}")
                risky_domains.append(domain)
            if any(ch.isdigit() for ch in domain):
                risk += 0.10
                reasons.append("Email domain contains digits")
                risky_domains.append(domain)
            if company_token and company_token not in re.sub(r'[^a-z0-9]+', '', domain):
                risk += 0.05
                reasons.append("Email domain does not resemble company name")
                risky_domains.append(domain)
        risk = max(0.0, min(risk, 1.0))
        return risk, list(dict.fromkeys(reasons)), list(dict.fromkeys(risky_domains))

    def parse_salary_to_annual(self, salary_text):
        """Parse salary text to approximate annual amount."""
        if not salary_text or not isinstance(salary_text, str):
            return None, None, []
        s = salary_text.lower()
        currency = None
        if 'inr' in s or 'rs' in s or 'rupee' in s:
            currency = 'INR'
        elif 'usd' in s or '$' in salary_text or 'dollar' in s:
            currency = 'USD'
        elif 'eur' in s or '€' in salary_text:
            currency = 'EUR'
        elif 'gbp' in s or '£' in salary_text:
            currency = 'GBP'
        raw_nums = []
        lpa_pat = re.compile(r'(\d+(?:\.\d+)?)\s*(lpa|lac|lakh|lakhs)')
        lpa_match = lpa_pat.findall(s)
        if lpa_match:
            vals = [float(num) for num, _ in lpa_match]
            return max(vals) * 100000.0, currency or 'INR', vals
        km_pat = re.compile(r'(\d+(?:\.\d+)?)\s*([km])\b')
        for m in km_pat.findall(s):
            mult = 1000.0 if m[1] == 'k' else 1000000.0
            raw_nums.append(float(m[0]) * mult)
        num_pat = re.compile(r'(\d[\d,]*\.?\d*)')
        for n in num_pat.findall(s):
            try:
                raw_nums.append(float(n.replace(',', '')))
            except Exception:
                continue
        if not raw_nums:
            return None, currency, []
        amt = max(raw_nums)
        multiplier = 1.0
        if any(x in s for x in ['per hour', '/hr', 'hourly']):
            multiplier = 40 * 52
        elif any(x in s for x in ['per day', '/day', 'daily']):
            multiplier = 5 * 52
        elif any(x in s for x in ['per week', '/week', 'weekly']):
            multiplier = 52
        elif any(x in s for x in ['per month', '/month', 'monthly']):
            multiplier = 12
        return amt * multiplier, currency, raw_nums$' in salary_text:
            currency = 'USD'
        elif 'eur' in s:
            currency = 'EUR'
        elif 'gbp' in s:
            currency = 'GBP'
        raw_nums = []
        lpa_pat = re.compile(r'(\d+(?:\.\d+)?)\s*(lpa|lac|lakh|lakhs)')
        lpa_match = lpa_pat.findall(s)
        if lpa_match:
            vals = [float(num) for num, _ in lpa_match]
            return max(vals) * 100000.0, currency or 'INR', vals
        km_pat = re.compile(r'(\d+(?:\.\d+)?)\s*([km])\b')
        for m in km_pat.findall(s):
            mult = 1000.0 if m[1] == 'k' else 1000000.0
            raw_nums.append(float(m[0]) * mult)
        num_pat = re.compile(r'(\d[\d,]*\.?\d*)')
        for n in num_pat.findall(s):
            try:
                raw_nums.append(float(n.replace(',', '')))
            except Exception:
                continue
        if not raw_nums:
            return None, currency, []
        amt = max(raw_nums)
        multiplier = 1.0
        if any(x in s for x in ['per hour', '/hr', 'hourly']):
            multiplier = 40 * 52
        elif any(x in s for x in ['per day', '/day', 'daily']):
            multiplier = 5 * 52
        elif any(x in s for x in ['per week', '/week', 'weekly']):
            multiplier = 52
        elif any(x in s for x in ['per month', '/month', 'monthly']):
            multiplier = 12
        return amt * multiplier, currency, raw_nums

    def score_salary_outlier(self, salary_text):
        """Heuristic salary outlier detection."""
        annual, currency, _ = self.parse_salary_to_annual(salary_text)
        if annual is None:
            return 0.0, [], None
        reasons = []
        risk = 0.0
        if annual >= 600000:
            risk = 0.6
            reasons.append("Salary claim is extremely high for most roles")
        elif annual >= 300000:
            risk = 0.35
            reasons.append("Salary claim is unusually high")
        if salary_text and isinstance(salary_text, str):
            s = salary_text.lower()
            if 'weekly' in s and annual >= 260000:
                risk = max(risk, 0.5)
                reasons.append("High weekly pay claims are common in scams")
            if any(x in s for x in ['no experience', 'no experience required']) and annual >= 200000:
                risk = max(risk, 0.55)
                reasons.append("High pay combined with no experience is suspicious")
        if currency is None:
            risk = min(1.0, risk + 0.05)
        return max(0.0, min(risk, 1.0)), list(dict.fromkeys(reasons)), annual

    def keyword_anomaly_detection(self, text):
        """Keyword anomaly detection combining pattern phrases and stylistic anomalies."""
        if not text or not isinstance(text, str):
            return 0.0, [], []
        t = text
        tl = text.lower()
        detected = list(self.detect_scam_patterns(text))
        for phrase in self.extra_scam_phrases:
            if phrase in tl and phrase not in detected:
                detected.append(phrase)
        reasons = []
        risk = 0.0
        money_pat = re.compile(r'[$\u20b9\u20ac\xa3]')
        caps_pat = re.compile(r'\b[A-Z]{4,}\b')
        money_symbols = len(money_pat.findall(t))
        exclamations = t.count('!')
        allcaps_words = caps_pat.findall(t)
        if money_symbols >= 5:
            risk += 0.15
            reasons.append("Excessive money symbols in text")
        if exclamations >= 5:
            risk += 0.10
            reasons.append("Excessive exclamation marks (pressure tactics)")
        if len(allcaps_words) >= 6:
            risk += 0.10
            reasons.append("Excessive ALL-CAPS words")
        if len(detected) >= 4:
            risk += 0.25
            reasons.append("Multiple scam indicator phrases detected")
        elif len(detected) >= 2:
            risk += 0.15
            reasons.append("Several scam indicator phrases detected")
        elif len(detected) == 1:
            risk += 0.05
        return max(0.0, min(risk, 1.0)), list(dict.fromkeys(detected)), list(dict.fromkeys(reasons))

    def company_reputation_score(self, company_name, company_url=None):
        """Offline heuristic company reputation score in [0,1] (higher = better)."""
        if not isinstance(company_name, str) or not company_name.strip():
            return 0.2, ["Missing company name"]
        name = company_name.strip()
        nl = name.lower()
        reasons = []
        score = 0.6
        if len(name) < 3:
            score -= 0.3
            reasons.append("Company name looks too short")
        if any(x in nl for x in ['confidential', 'private', 'unknown', 'n/a']):
            score -= 0.25
            reasons.append("Company name is vague or hidden")
        if re.search(r'\b(llc|inc|ltd|limited|pvt)\b', nl):
            score += 0.1
            reasons.append("Company name includes legal suffix")
        if company_url and isinstance(company_url, str):
            try:
                host = urlparse(company_url).netloc.lower()
                if host:
                    token = re.sub(r'[^a-z0-9]+', '', nl)
                    host_clean = re.sub(r'[^a-z0-9]+', '', host)
                    if token and token[:6] and token[:6] in host_clean:
                        score += 0.1
                        reasons.append("Company website domain resembles company name")
            except Exception:
                pass
        return max(0.0, min(score, 1.0)), reasons


# Global singleton
preprocessor = TextPreprocessor()
