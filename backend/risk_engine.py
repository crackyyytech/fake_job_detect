"""
Advanced Fraud Risk Engine
Combines ML score with rule-based signals + keyword highlighting.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Any


@dataclass
class RiskEngineResult:
    adjusted_probability_pct: float  # 0..100
    ml_probability_pct: float  # 0..100
    suspicious_keywords: list[str]
    signals: dict[str, Any]
    highlighted_description_html: str


def _escape(text: str) -> str:
    return html.escape(text or "", quote=False)


def highlight_phrases(text: str, phrases: list[str]) -> str:
    """
    Highlight phrases inside text (case-insensitive), returning safe HTML.
    The original text is HTML-escaped; highlights are injected as <mark>.
    """
    raw = text or ""
    if not raw.strip() or not phrases:
        return f"<div class='ajs-highlight'>{_escape(raw)}</div>"

    # Work on escaped text; but matching should be based on raw.
    # Approach: find match spans in raw (case-insensitive), then rebuild escaped HTML with marks.
    lower = raw.lower()
    spans: list[tuple[int, int, str]] = []
    for p in phrases:
        if not p or not isinstance(p, str):
            continue
        needle = p.strip().lower()
        if not needle:
            continue
        start = 0
        while True:
            idx = lower.find(needle, start)
            if idx == -1:
                break
            spans.append((idx, idx + len(needle), raw[idx: idx + len(needle)]))
            start = idx + len(needle)

    if not spans:
        return f"<div class='ajs-highlight'>{_escape(raw)}</div>"

    # Merge overlaps
    spans.sort(key=lambda x: (x[0], x[1]))
    merged: list[tuple[int, int]] = []
    for s, e, _ in spans:
        if not merged or s > merged[-1][1]:
            merged.append((s, e))
        else:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))

    parts: list[str] = []
    cur = 0
    for s, e in merged:
        if cur < s:
            parts.append(_escape(raw[cur:s]))
        parts.append(f"<mark class='ajs-mark'>{_escape(raw[s:e])}</mark>")
        cur = e
    if cur < len(raw):
        parts.append(_escape(raw[cur:]))

    return "<div class='ajs-highlight'>" + "".join(parts) + "</div>"


def compute_risk(
    *,
    ml_probability_pct: float,
    title: str,
    company: str,
    description: str,
    salary: str,
    preprocessor,
) -> RiskEngineResult:
    """
    Combine ML probability with additional heuristic signals.
    Upgraded: weighted ensemble, trusted company bypass, richer signals.
    """
    combined = " ".join([x for x in [title, company, salary, description] if x])

    # --- Keyword anomaly ---
    kw_risk, kw_hits, kw_reasons = preprocessor.keyword_anomaly_detection(combined)

    # --- Email domain risk ---
    emails = preprocessor.extract_emails(combined)
    email_risk, email_reasons, risky_domains = preprocessor.score_email_domain_risk(emails, company_name=company)

    # --- Salary outlier ---
    sal_risk, sal_reasons, annual_est = preprocessor.score_salary_outlier(salary or "")

    # --- Company reputation ---
    rep_score, rep_reasons = preprocessor.company_reputation_score(company, company_url=None)
    rep_risk = max(0.0, min(1.0, 1.0 - float(rep_score)))

    # --- Text stats anomaly ---
    stats = preprocessor.get_text_stats(combined)
    text_risk = 0.0
    text_reasons = []
    if stats.get('exclamation_count', 0) >= 8:
        text_risk += 0.12
        text_reasons.append("Excessive exclamation marks")
    if stats.get('caps_ratio', 0) > 0.15:
        text_risk += 0.10
        text_reasons.append("Unusually high proportion of CAPS text")
    if stats.get('money_symbols', 0) >= 6:
        text_risk += 0.10
        text_reasons.append("Excessive money symbols")
    if stats.get('length', 0) < 80:
        text_risk += 0.08
        text_reasons.append("Very short job description")
    if stats.get('phone_count', 0) >= 2:
        text_risk += 0.06
        text_reasons.append("Multiple phone numbers in posting")
    text_risk = min(text_risk, 0.5)

    # --- Trusted company bypass (reduce false positives) ---
    trust_discount = 0.0
    if hasattr(preprocessor, 'is_trusted_company') and preprocessor.is_trusted_company(company):
        trust_discount = 15.0  # reduce final score for known trusted companies

    # --- Weighted ensemble ---
    heur_boost = (
        22.0 * float(kw_risk) +
        18.0 * float(email_risk) +
        18.0 * float(sal_risk) +
        10.0 * rep_risk +
        12.0 * text_risk
    )

    adjusted = max(0.0, min(100.0, float(ml_probability_pct) + heur_boost - trust_discount))

    suspicious_keywords = list(dict.fromkeys((kw_hits or [])))
    highlighted = highlight_phrases(description or combined, suspicious_keywords)

    signals = {
        "keyword_anomaly": {
            "risk": round(float(kw_risk), 2),
            "reasons": kw_reasons,
            "hits": kw_hits,
        },
        "salary_outlier": {
            "risk": round(float(sal_risk), 2),
            "annual_estimate": None if annual_est is None else round(float(annual_est), 2),
            "reasons": sal_reasons,
        },
        "email_domain_risk": {
            "risk": round(float(email_risk), 2),
            "emails_found": emails,
            "risky_domains": risky_domains,
            "reasons": email_reasons,
        },
        "company_reputation": {
            "score": round(float(rep_score), 2),
            "reasons": rep_reasons,
            "trusted": trust_discount > 0,
        },
        "text_anomaly": {
            "risk": round(text_risk, 2),
            "reasons": text_reasons,
            "stats": stats,
        },
    }

    return RiskEngineResult(
        adjusted_probability_pct=adjusted,
        ml_probability_pct=float(ml_probability_pct),
        suspicious_keywords=suspicious_keywords,
        signals=signals,
        highlighted_description_html=highlighted,
    )

