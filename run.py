#!/usr/bin/env python
"""
Quick start script for Fake Job Detection System
"""

import os
import sys
import subprocess


def check_requirements():
    """Check if all requirements are met"""
    print("Checking requirements...")

    if sys.version_info < (3, 8):
        print("[FAIL] Python 3.8+ is required (found {}.{})".format(*sys.version_info[:2]))
        return False
    print(f"[OK]   Python {sys.version_info.major}.{sys.version_info.minor}")

    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("[WARN] Virtual environment not detected — consider activating one first")

    try:
        import flask
        import sklearn
        import nltk
        print("[OK]   Required packages installed")
    except ImportError as e:
        print(f"[FAIL] Missing package: {e.name}")
        answer = input("       Install requirements now? [y/N]: ").strip().lower()
        if answer == 'y':
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
            print("[OK]   Packages installed — restarting checks")
            import flask, sklearn, nltk  # noqa: F811
        else:
            print("       Run: pip install -r requirements.txt")
            return False

    import nltk
    for corpus in ['corpora/stopwords', 'tokenizers/punkt', 'corpora/wordnet']:
        try:
            nltk.data.find(corpus)
        except LookupError:
            name = corpus.split('/')[-1]
            print(f"[DL]   Downloading NLTK data: {name}")
            nltk.download(name, quiet=True)
    print("[OK]   NLTK data ready")

    if not os.path.exists('model/model.pkl'):
        print("[WARN] model/model.pkl not found — running in rule-only mode")
        print("       To train: python train_model.py")
    else:
        print("[OK]   Model files found")

    if not os.path.exists('dataset/fake_job_postings.csv'):
        print("[INFO] Dataset not found (only needed for training)")

    return True


def main():
    print("=" * 60)
    print("  JobGuard AI — Fake Job Detection System")
    print("=" * 60)

    if not check_requirements():
        print("\n[FAIL] Fix the issues above and try again.")
        sys.exit(1)

    print()
    print("=" * 60)
    print("  All checks passed — starting server")
    print("=" * 60)
    print()
    print("  Web UI   : http://localhost:5000")
    print("  Dashboard: http://localhost:5000/dashboard")
    print("  API docs : http://localhost:5000/api/health")
    print()
    print("  Press Ctrl+C to stop")
    print("=" * 60)
    print()

    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    from app import app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)


if __name__ == '__main__':
    main()
