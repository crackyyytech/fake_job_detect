"""
Flask Web Application — Upgraded
Production-ready backend with batch scan, CSV export, structured logging, and full API.
"""

import os
import json
import sqlite3
import logging
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response
from predict import detector
from preprocess import preprocessor
from dotenv import load_dotenv

try:
    from flask_cors import CORS
except Exception:
    CORS = None

try:
    from flask_limiter import Limiter
    from flask_limiter.util import get_remote_address
except Exception:
    Limiter = None
    get_remote_address = None

load_dotenv()

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
)
logger = logging.getLogger(__name__)

app = Flask(__name__,
            template_folder='../templates',
            static_folder='../static')

app.config['JSON_SORT_KEYS'] = False

# ── CORS ──────────────────────────────────────────────────────────────────────
if CORS is not None:
    cors_origins = os.getenv("CORS_ORIGINS", "*")
    cors_origins = [o.strip() for o in cors_origins.split(",")] if cors_origins != "*" else "*"
    CORS(app, resources={r"/api/*": {"origins": cors_origins},
                         r"/scan-job": {"origins": cors_origins}},
         supports_credentials=False)

# ── Rate Limiting ─────────────────────────────────────────────────────────────
limiter = None
if Limiter is not None and get_remote_address is not None:
    limiter = Limiter(
        key_func=get_remote_address,
        app=app,
        default_limits=[os.getenv("RATE_LIMIT_DEFAULT", "120 per minute")],
        storage_uri=os.getenv("RATE_LIMIT_STORAGE_URI", "memory://"),
    )

# ── Database ──────────────────────────────────────────────────────────────────
DATABASE_PATH = os.path.join('database', 'database.db')


def init_database():
    """
    Initialize SQLite database
    """
    os.makedirs('database', exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Create scans table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_text TEXT NOT NULL,
            prediction TEXT NOT NULL,
            probability REAL NOT NULL,
            risk_level TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Lightweight "migration": add new columns if missing (keeps existing data)
    cursor.execute("PRAGMA table_info(scans)")
    existing_cols = {row[1] for row in cursor.fetchall()}

    def add_col(name, coldef):
        if name not in existing_cols:
            cursor.execute(f"ALTER TABLE scans ADD COLUMN {name} {coldef}")

    add_col("title", "TEXT")
    add_col("company", "TEXT")
    add_col("description", "TEXT")
    add_col("salary", "TEXT")
    add_col("source", "TEXT")          # linkedin / indeed / glassdoor / naukri / web
    add_col("url", "TEXT")
    add_col("fraud_probability", "REAL")  # 0..1
    add_col("suspicious_keywords", "TEXT") # JSON string
    add_col("signals_json", "TEXT")        # JSON string
    add_col("highlighted_html", "TEXT")    # HTML snippet for UI
    
    conn.commit()
    conn.close()

# Ensure DB exists + migrations applied even when started via run.py import
try:
    init_database()
except Exception as e:
    print(f"Database init error: {str(e)}")

def save_scan(job_text, prediction, probability, risk_level):
    """
    Save scan result to database (legacy).
    """
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO scans (job_text, prediction, probability, risk_level)
            VALUES (?, ?, ?, ?)
        ''', (job_text[:500], prediction, probability, risk_level))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Database error: {str(e)}")
        return False

def save_scan_v2(*, payload, result, source="web", url=""):
    """
    Save structured scan record. Backward compatible with existing table.
    """
    try:
        import json

        title = (payload.get("title") or "") if isinstance(payload, dict) else ""
        company = (payload.get("company") or "") if isinstance(payload, dict) else ""
        description = (payload.get("description") or "") if isinstance(payload, dict) else ""
        salary = (payload.get("salary") or "") if isinstance(payload, dict) else ""

        # For legacy charts we keep `probability` in 0..100
        fraud_prob_01 = float(result.get("fraud_probability", 0.0) or 0.0)
        probability_pct = fraud_prob_01 * 100.0

        combined_text = " ".join([str(payload.get(k, "")) for k in ["title", "company", "salary", "description"]]) if isinstance(payload, dict) else ""

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO scans (
              job_text, prediction, probability, risk_level,
              title, company, description, salary, source, url,
              fraud_probability, suspicious_keywords, signals_json, highlighted_html
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                (combined_text or "")[:500],
                (result.get("prediction") or "UNKNOWN").replace("SUSPICIOUS JOB", "SUSPICIOUS"),
                probability_pct,
                result.get("risk_level") or "UNKNOWN",
                title[:200],
                company[:200],
                description[:5000],
                salary[:200],
                (source or "web")[:50],
                (url or "")[:500],
                fraud_prob_01,
                json.dumps(result.get("suspicious_keywords") or []),
                json.dumps(result.get("signals") or {}),
                (result.get("highlighted_description_html") or "")[:8000],
            ),
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Database error (v2): {str(e)}")
        return False

def get_statistics():
    """
    Get scan statistics from database
    """
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Total scans
        cursor.execute('SELECT COUNT(*) FROM scans')
        total_scans = cursor.fetchone()[0]
        
        # Fake jobs
        cursor.execute('SELECT COUNT(*) FROM scans WHERE prediction = "FAKE JOB"')
        fake_jobs = cursor.fetchone()[0]
        
        # Real jobs
        cursor.execute('SELECT COUNT(*) FROM scans WHERE prediction = "REAL JOB"')
        real_jobs = cursor.fetchone()[0]
        
        # Suspicious jobs
        cursor.execute('SELECT COUNT(*) FROM scans WHERE prediction = "SUSPICIOUS"')
        suspicious_jobs = cursor.fetchone()[0]
        
        # Average fraud probability
        cursor.execute('SELECT AVG(probability) FROM scans')
        avg_probability = cursor.fetchone()[0] or 0
        
        conn.close()
        
        return {
            'total_scans': total_scans,
            'fake_jobs': fake_jobs,
            'real_jobs': real_jobs,
            'suspicious_jobs': suspicious_jobs,
            'avg_probability': round(avg_probability, 2)
        }
    except Exception as e:
        print(f"Statistics error: {str(e)}")
        return {
            'total_scans': 0,
            'fake_jobs': 0,
            'real_jobs': 0,
            'suspicious_jobs': 0,
            'avg_probability': 0
        }

def get_analytics(days=14):
    """
    Analytics for dashboard charts:
    - daily scan activity
    - risk level distribution
    - fraud detection rate
    """
    days = int(days) if str(days).isdigit() else 14
    days = max(1, min(days, 60))

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Daily scan activity (last N days)
    cursor.execute(
        """
        SELECT date(timestamp) as d, COUNT(*) as c
        FROM scans
        WHERE date(timestamp) >= date('now', ?)
        GROUP BY date(timestamp)
        ORDER BY d ASC
        """,
        (f"-{days - 1} days",),
    )
    rows = cursor.fetchall()
    daily = {r[0]: int(r[1]) for r in rows}

    # Build continuous date labels to avoid missing days
    cursor.execute(
        """
        WITH RECURSIVE dates(d) AS (
          SELECT date('now', ?)
          UNION ALL
          SELECT date(d, '+1 day') FROM dates WHERE d < date('now')
        )
        SELECT d FROM dates
        """,
        (f"-{days - 1} days",),
    )
    labels = [r[0] for r in cursor.fetchall()]
    daily_counts = [daily.get(d, 0) for d in labels]

    # Risk level distribution
    cursor.execute(
        """
        SELECT risk_level, COUNT(*)
        FROM scans
        GROUP BY risk_level
        """
    )
    risk_dist = {str(r[0] or "UNKNOWN"): int(r[1]) for r in cursor.fetchall()}

    # Fraud detection rate (fake / total)
    cursor.execute("SELECT COUNT(*) FROM scans")
    total = int(cursor.fetchone()[0] or 0)
    cursor.execute("SELECT COUNT(*) FROM scans WHERE prediction = 'FAKE JOB'")
    fake = int(cursor.fetchone()[0] or 0)
    fraud_rate = 0 if total == 0 else round((fake / total) * 100.0, 2)

    conn.close()

    return {
        "days": days,
        "daily_scan_activity": {
            "labels": labels,
            "counts": daily_counts,
        },
        "risk_level_distribution": risk_dist,
        "fraud_detection_rate_pct": fraud_rate,
    }

@app.route('/')
def index():
    """
    Home page
    """
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """
    Admin dashboard
    """
    stats = get_statistics()
    return render_template('dashboard.html', stats=stats)

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    API endpoint for job prediction
    """
    try:
        data = request.get_json()
        
        if not data or 'job_text' not in data:
            return jsonify({
                'error': 'No job text provided'
            }), 400
        
        job_text = data['job_text']
        
        if not job_text or len(job_text.strip()) < 10:
            return jsonify({
                'error': 'Job text too short. Please provide more details.'
            }), 400
        
        # Get prediction
        result = detector.predict(job_text)
        
        # Check for errors
        if 'error' in result:
            return jsonify(result), 500
        
        # Save to database
        save_scan(
            job_text,
            result['prediction'],
            result['probability'],
            result['risk_level']
        )
        
        # Add explanation
        result['explanation'] = detector.get_explanation(result)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    API endpoint for comprehensive job analysis
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'error': 'No data provided'
            }), 400
        
        # Analyze job posting
        result = detector.analyze_job_posting(data)
        
        # Check for errors
        if 'error' in result:
            return jsonify(result), 500
        
        # Save to database
        combined_text = ' '.join([
            str(data.get(field, '')) 
            for field in ['title', 'description', 'requirements']
        ])
        
        save_scan(
            combined_text,
            result['prediction'],
            result['probability'],
            result['risk_level']
        )
        
        # Add explanation
        result['explanation'] = detector.get_explanation(result)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/statistics')
def statistics():
    """
    API endpoint for statistics
    """
    try:
        stats = get_statistics()
        return jsonify(stats)
    except Exception as e:
        return jsonify({
            'error': f'Error fetching statistics: {str(e)}'
        }), 500

@app.route('/api/health')
def health():
    """
    Health check endpoint
    """
    return jsonify({
        'status': 'healthy',
        'model_loaded': detector.model_loaded,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/analytics')
def analytics():
    """
    API endpoint for dashboard analytics.
    """
    try:
        days = request.args.get("days", "14")
        data = get_analytics(days=days)
        return jsonify(data)
    except Exception as e:
        return jsonify({
            'error': f'Error fetching analytics: {str(e)}'
        }), 500

@app.route('/api/scans')
def scans_feed():
    """
    Recent scans feed for dashboards/alerts.
    Query params:
      - limit (default 25, max 200)
      - page (default 1, 1-indexed)
      - risk_level (optional)
      - source (optional)
    """
    try:
        limit = request.args.get("limit", "25")
        limit = int(limit) if str(limit).isdigit() else 25
        limit = max(1, min(limit, 200))
        page = request.args.get("page", "1")
        page = int(page) if str(page).isdigit() else 1
        page = max(1, page)
        offset = (page - 1) * limit
        risk_level = (request.args.get("risk_level") or "").strip()
        source = (request.args.get("source") or "").strip()

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        where = []
        params = []
        if risk_level:
            where.append("risk_level = ?")
            params.append(risk_level)
        if source:
            where.append("source = ?")
            params.append(source)

        where_sql = ("WHERE " + " AND ".join(where)) if where else ""
        cursor.execute(
            f"""
            SELECT
              id, timestamp, source, url,
              title, company, salary,
              prediction, risk_level, fraud_probability, probability,
              suspicious_keywords
            FROM scans
            {where_sql}
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (*params, limit, offset),
        )
        rows = cursor.fetchall()

        # Total count for pagination metadata
        cursor.execute(f"SELECT COUNT(*) FROM scans {where_sql}", params)
        total = cursor.fetchone()[0]
        conn.close()

        import json
        out = []
        for r in rows:
            kws = []
            try:
                raw = r[11]
                if raw is None or raw == "":
                    kws = []
                else:
                    kws = json.loads(raw)
                    if not isinstance(kws, list):
                        kws = []
            except Exception:
                kws = []
            out.append({
                "id": r[0],
                "timestamp": r[1],
                "source": r[2],
                "url": r[3],
                "title": r[4],
                "company": r[5],
                "salary": r[6],
                "prediction": r[7],
                "risk_level": r[8],
                "fraud_probability": r[9],
                "probability_pct": r[10],
                "suspicious_keywords": kws,
            })

        return jsonify({"items": out, "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": max(1, -(-total // limit)),  # ceiling division
        }})
    except Exception as e:
        return jsonify({'error': f'Error fetching scans: {str(e)}'}), 500

def _validate_scan_job_payload(data):
    if not isinstance(data, dict):
        return "Invalid JSON body"

    # Required by spec: title/company/description/salary (but keep tolerant)
    title = data.get("title", "")
    company = data.get("company", "")
    description = data.get("description", "")
    salary = data.get("salary", "")

    for field_name, value in [("title", title), ("company", company), ("description", description), ("salary", salary)]:
        if value is None:
            continue
        if not isinstance(value, str):
            return f"Field '{field_name}' must be a string"

    if not description or len(description.strip()) < 10:
        return "Job description too short. Please provide more details."

    # Basic size guard (prevents abuse)
    total_len = sum(len((data.get(k) or "")) for k in ["title", "company", "description", "salary"])
    if total_len > 25000:
        return "Payload too large"

    return None

@app.route('/scan-job', methods=['POST'])
def scan_job():
    """
    Browser-extension friendly endpoint.
    Matches requested API design/response shape.
    """
    try:
        data = request.get_json(silent=True)
        err = _validate_scan_job_payload(data)
        if err:
            return jsonify({"error": err}), 400

        result = detector.scan_job(data)
        if 'error' in result:
            return jsonify(result), 500

        # Save to database (structured)
        source = request.headers.get("X-Job-Source", "") or data.get("source", "") or "web"
        url = request.headers.get("X-Job-Url", "") or data.get("url", "") or ""
        save_scan_v2(payload=data, result=result, source=source, url=url)

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# Back-compat alias under /api
@app.route('/api/scan-job', methods=['POST'])
def api_scan_job():
    return scan_job()


@app.route('/api/batch-scan', methods=['POST'])
def batch_scan():
    """
    Batch scan multiple job postings at once.
    Body: { "jobs": [ {title, company, description, salary}, ... ] }
    Returns: { "results": [...], "summary": {...} }
    """
    try:
        data = request.get_json(silent=True)
        if not data or 'jobs' not in data:
            return jsonify({'error': 'Provide a "jobs" array'}), 400

        jobs = data['jobs']
        if not isinstance(jobs, list) or len(jobs) == 0:
            return jsonify({'error': '"jobs" must be a non-empty array'}), 400
        if len(jobs) > 50:
            return jsonify({'error': 'Maximum 50 jobs per batch'}), 400

        results = detector.batch_scan(jobs)

        # Save each to DB
        source = request.headers.get("X-Job-Source", "batch")
        for i, r in enumerate(results):
            if 'error' not in r:
                save_scan_v2(payload=jobs[i], result=r, source=source, url="")

        # Summary
        fake = sum(1 for r in results if 'FAKE' in (r.get('prediction') or ''))
        suspicious = sum(1 for r in results if 'SUSPICIOUS' in (r.get('prediction') or ''))
        real = sum(1 for r in results if 'REAL' in (r.get('prediction') or ''))
        avg_prob = 0.0
        valid = [r for r in results if isinstance(r.get('fraud_probability'), (int, float))]
        if valid:
            avg_prob = sum(r['fraud_probability'] for r in valid) / len(valid)

        return jsonify({
            'results': results,
            'summary': {
                'total': len(results),
                'fake': fake,
                'suspicious': suspicious,
                'real': real,
                'avg_fraud_probability': round(avg_prob, 3),
            }
        })
    except Exception as e:
        logger.exception("Batch scan error")
        return jsonify({'error': f'Batch scan error: {e}'}), 500


@app.route('/api/export/csv')
def export_csv():
    """
    Export all scans as CSV download.
    Query params: limit (default 1000), risk_level (optional)
    """
    try:
        limit = int(request.args.get('limit', 1000))
        limit = max(1, min(limit, 5000))
        risk_filter = (request.args.get('risk_level') or '').strip()

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        where = f"WHERE risk_level = ?" if risk_filter else ""
        params = (risk_filter, limit) if risk_filter else (limit,)
        cursor.execute(
            f"SELECT id, timestamp, source, title, company, salary, prediction, risk_level, probability, suspicious_keywords FROM scans {where} ORDER BY id DESC LIMIT ?",
            params
        )
        rows = cursor.fetchall()
        conn.close()

        import io
        import csv
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['ID', 'Timestamp', 'Source', 'Title', 'Company', 'Salary',
                         'Prediction', 'Risk Level', 'Fraud %', 'Suspicious Keywords'])
        for row in rows:
            writer.writerow(row)

        csv_data = output.getvalue()
        return Response(
            csv_data,
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment; filename=scans_export.csv'}
        )
    except Exception as e:
        return jsonify({'error': f'Export error: {e}'}), 500


@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """
    Accept user feedback on a scan result (false positive / false negative reporting).
    Body: { "scan_id": int, "correct_label": "REAL JOB"|"FAKE JOB"|"SUSPICIOUS", "comment": str }
    """
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        scan_id = data.get('scan_id')
        correct_label = (data.get('correct_label') or '').strip().upper()
        comment = (data.get('comment') or '')[:500]

        if not scan_id or not isinstance(scan_id, int):
            return jsonify({'error': 'scan_id (integer) is required'}), 400

        valid_labels = {'REAL JOB', 'FAKE JOB', 'SUSPICIOUS'}
        if correct_label not in valid_labels:
            return jsonify({'error': f'correct_label must be one of: {", ".join(valid_labels)}'}), 400

        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Ensure feedback table exists
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER NOT NULL,
                correct_label TEXT NOT NULL,
                comment TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Verify scan exists
        cursor.execute('SELECT id FROM scans WHERE id = ?', (scan_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'error': f'Scan {scan_id} not found'}), 404

        cursor.execute(
            'INSERT INTO feedback (scan_id, correct_label, comment) VALUES (?, ?, ?)',
            (scan_id, correct_label, comment)
        )
        conn.commit()
        conn.close()

        logger.info(f"Feedback received: scan_id={scan_id}, label={correct_label}")
        return jsonify({'ok': True, 'message': 'Feedback recorded. Thank you!'})
    except Exception as e:
        return jsonify({'error': f'Feedback error: {str(e)}'}), 500


@app.route('/api/keywords/top')
def top_keywords():
    """
    Return top suspicious keywords from recent scans.
    """
    try:
        limit = int(request.args.get('limit', 20))
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT suspicious_keywords FROM scans WHERE suspicious_keywords IS NOT NULL AND suspicious_keywords != '' ORDER BY id DESC LIMIT 500")
        rows = cursor.fetchall()
        conn.close()

        from collections import Counter
        counter = Counter()
        for (raw,) in rows:
            try:
                kws = json.loads(raw)
                if isinstance(kws, list):
                    counter.update(kws)
            except Exception:
                pass

        top = [{'keyword': k, 'count': v} for k, v in counter.most_common(limit)]
        return jsonify({'top_keywords': top})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/model/info')
def model_info():
    """Return model metadata."""
    info_path = os.path.join('model', 'model_info.json')
    data = {}
    if os.path.exists(info_path):
        try:
            with open(info_path) as f:
                data = json.load(f)
        except Exception:
            pass
    data['model_loaded'] = detector.model_loaded
    data['model_class'] = detector.model_name
    return jsonify(data)


if __name__ == '__main__':
    init_database()
    logger.info("=" * 55)
    logger.info("  Fake Job Detection System — Starting")
    logger.info("=" * 55)
    logger.info(f"  Model : {'✓ ' + detector.model_name if detector.model_loaded else '✗ Not loaded (run train_model.py)'}")
    logger.info("  URL   : http://localhost:5000")
    logger.info("  Dash  : http://localhost:5000/dashboard")
    logger.info("=" * 55)
    app.run(debug=True, host='0.0.0.0', port=5000)
