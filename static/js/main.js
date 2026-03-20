/* ============================================================
   JobGuard AI — Main Frontend JS
   Handles: 3 tabs (Paste / Structured / Batch), new API shape,
   signal cards, batch results, char counter, health check.
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  /* ── DOM refs ─────────────────────────────────────────── */
  const scanForm      = document.getElementById('scanForm');
  const advancedForm  = document.getElementById('advancedForm');
  const batchScanBtn  = document.getElementById('batchScanBtn');
  const jobText       = document.getElementById('jobText');
  const charCounter   = document.getElementById('charCounter');
  const loadingSpinner = document.getElementById('loadingSpinner');
  const resultsSection = document.getElementById('resultsSection');

  /* ── Char counter ─────────────────────────────────────── */
  if (jobText && charCounter) {
    jobText.addEventListener('input', () => {
      const n = jobText.value.length;
      charCounter.textContent = `${n} character${n !== 1 ? 's' : ''}`;
      charCounter.className = n < 10 ? 'text-danger small' : 'text-success small';
    });
  }

  /* ── Health check → navbar badge ─────────────────────── */
  (async () => {
    try {
      const r = await fetch('/api/health');
      const d = await r.json();
      const badge = document.getElementById('navModelStatus');
      if (badge) {
        if (d.model_loaded) {
          badge.className = 'badge bg-success px-3 py-2';
          badge.innerHTML = '<i class="fas fa-circle-dot me-1"></i>AI Online';
        } else {
          badge.className = 'badge bg-warning text-dark px-3 py-2';
          badge.innerHTML = '<i class="fas fa-circle-dot me-1"></i>Rule Mode';
        }
      }
    } catch (_) {}
  })();

  /* ── Tab 1: Paste text ────────────────────────────────── */
  if (scanForm) {
    scanForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const text = (jobText?.value || '').trim();
      if (text.length < 10) { showToast('Please enter at least 10 characters.', 'warning'); return; }
      await runScan({ title: '', company: '', description: text, salary: '' });
    });
  }

  /* ── Tab 2: Structured fields ─────────────────────────── */
  if (advancedForm) {
    advancedForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const desc = (document.getElementById('adv_description')?.value || '').trim();
      if (desc.length < 10) { showToast('Job description is required (min 10 chars).', 'warning'); return; }
      await runScan({
        title:       (document.getElementById('adv_title')?.value || '').trim(),
        company:     (document.getElementById('adv_company')?.value || '').trim(),
        salary:      (document.getElementById('adv_salary')?.value || '').trim(),
        description: desc,
      });
    });
  }

  /* ── Tab 3: Batch scan ────────────────────────────────── */
  if (batchScanBtn) {
    batchScanBtn.addEventListener('click', async () => {
      const raw = (document.getElementById('batchText')?.value || '').trim();
      if (!raw) { showToast('Please enter job descriptions.', 'warning'); return; }
      await runBatchScan(raw);
    });
  }

  /* ── Core scan function ───────────────────────────────── */
  async function runScan(payload) {
    showLoading(true);
    const t0 = Date.now();
    try {
      const resp = await fetch('/scan-job', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      if (!resp.ok) { showToast(data.error || 'Server error.', 'danger'); return; }
      renderResults(data, Date.now() - t0);
    } catch (err) {
      showToast('Network error — is the server running?', 'danger');
      console.error(err);
    } finally {
      showLoading(false);
    }
  }

  /* ── Batch scan function ──────────────────────────────── */
  async function runBatchScan(raw) {
    let jobs = [];

    // Try JSON array first
    try {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) {
        jobs = parsed;
      }
    } catch (_) {
      // Fall back: one description per line
      jobs = raw.split('\n')
        .map(l => l.trim())
        .filter(l => l.length >= 10)
        .map(l => ({ title: '', company: '', description: l, salary: '' }));
    }

    if (!jobs.length) { showToast('No valid job entries found.', 'warning'); return; }
    if (jobs.length > 50) { showToast('Maximum 50 jobs per batch.', 'warning'); return; }

    const btn = batchScanBtn;
    if (btn) { btn.disabled = true; btn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Scanning...'; }

    try {
      const resp = await fetch('/api/batch-scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ jobs }),
      });
      const data = await resp.json();
      if (!resp.ok) { showToast(data.error || 'Batch scan failed.', 'danger'); return; }
      renderBatchResults(data);
    } catch (err) {
      showToast('Network error during batch scan.', 'danger');
      console.error(err);
    } finally {
      if (btn) { btn.disabled = false; btn.innerHTML = '<i class="fas fa-layer-group me-2"></i>Batch Scan All'; }
    }
  }

  /* ── Render single result ─────────────────────────────── */
  function renderResults(data, elapsedMs) {
    if (!resultsSection) return;
    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

    const prob01 = typeof data.fraud_probability === 'number' ? data.fraud_probability : (data.probability || 0) / 100;
    const probPct = Math.round(prob01 * 100);
    const prediction = (data.prediction || 'UNKNOWN').replace('SUSPICIOUS JOB', 'SUSPICIOUS');
    const riskLevel  = data.risk_level || 'UNKNOWN';

    // Verdict banner
    const banner = document.getElementById('verdictBanner');
    if (banner) {
      banner.className = 'verdict-banner ' + verdictClass(prediction);
      document.getElementById('verdictIcon').innerHTML  = verdictIcon(prediction);
      document.getElementById('verdictLabel').textContent = prediction;
      document.getElementById('verdictSub').textContent   = riskLevel;
      document.getElementById('verdictScore').textContent = probPct + '%';
    }

    // Probability meter
    const fill = document.getElementById('probFill');
    const lbl  = document.getElementById('probLabel');
    if (fill) {
      setTimeout(() => {
        fill.style.width = probPct + '%';
        fill.className = 'prob-fill ' + fillClass(probPct);
      }, 80);
    }
    if (lbl) lbl.textContent = probPct + '%';

    // Signal cards
    renderSignalCards(data.signals || {});

    // Suspicious keywords
    const kwSec  = document.getElementById('keywordsSection');
    const kwList = document.getElementById('keywordsList');
    const kws = data.suspicious_keywords || [];
    if (kwSec && kwList) {
      if (kws.length) {
        kwSec.style.display = 'block';
        kwList.innerHTML = kws.map(k =>
          `<span class="kw-badge"><i class="fas fa-flag"></i>${escHtml(k)}</span>`
        ).join('');
      } else {
        kwSec.style.display = 'none';
      }
    }

    // Highlighted description
    const hlSec  = document.getElementById('highlightSection');
    const hlBox  = document.getElementById('highlightedDescription');
    if (hlSec && hlBox) {
      if (data.highlighted_description_html) {
        hlSec.style.display = 'block';
        hlBox.innerHTML = data.highlighted_description_html;
      } else {
        hlSec.style.display = 'none';
      }
    }

    // Explanation
    const expBox = document.getElementById('explanationBox');
    if (expBox) {
      const exp = data.explanation || buildExplanation(data, probPct, kws);
      expBox.textContent = exp;
      expBox.style.display = exp ? 'block' : 'none';
    }

    // Meta row
    const confEl  = document.getElementById('confidenceVal');
    const modelEl = document.getElementById('modelName');
    const timeEl  = document.getElementById('scanTime');
    if (confEl)  confEl.textContent  = (data.confidence || 0) + '%';
    if (modelEl) modelEl.textContent = data.model_name || 'ML Model';
    if (timeEl)  timeEl.textContent  = elapsedMs ? `${elapsedMs}ms` : '—';
  }

  /* ── Signal Cards ─────────────────────────────────────── */
  function renderSignalCards(signals) {
    const container = document.getElementById('signalCards');
    if (!container) return;

    const defs = [
      { key: 'keyword_anomaly',   label: 'Keyword Risk',    icon: 'fas fa-flag',              riskKey: 'risk' },
      { key: 'salary_outlier',    label: 'Salary Anomaly',  icon: 'fas fa-dollar-sign',       riskKey: 'risk' },
      { key: 'email_domain_risk', label: 'Email Domain',    icon: 'fas fa-envelope-circle-check', riskKey: 'risk' },
      { key: 'company_reputation',label: 'Company Trust',   icon: 'fas fa-building',          riskKey: null, scoreKey: 'score', invert: true },
      { key: 'text_anomaly',      label: 'Text Style',      icon: 'fas fa-font',              riskKey: 'risk' },
    ];

    container.innerHTML = defs.map(d => {
      const sig = signals[d.key] || {};
      let risk = 0;
      if (d.riskKey) {
        risk = typeof sig[d.riskKey] === 'number' ? sig[d.riskKey] : 0;
      } else if (d.scoreKey) {
        const score = typeof sig[d.scoreKey] === 'number' ? sig[d.scoreKey] : 0.5;
        risk = d.invert ? (1 - score) : score;
      }

      const pct = Math.round(risk * 100);
      const level = pct < 30 ? 'low' : pct < 60 ? 'mid' : 'high';
      const color = level === 'low' ? '#22c55e' : level === 'mid' ? '#f59e0b' : '#ef4444';
      const reasons = sig.reasons || [];
      const tip = reasons.length ? reasons.slice(0, 2).join(' | ') : (pct < 30 ? 'No issues detected' : 'Risk detected');

      return `
        <div class="col-6 col-md-4 col-lg-2-4">
          <div class="signal-card signal-${level}" title="${escHtml(tip)}">
            <div class="signal-name"><i class="${d.icon} me-1"></i>${d.label}</div>
            <div class="signal-val" style="color:${color}">${pct}%</div>
            <div class="signal-bar">
              <div class="signal-bar-fill" style="width:${pct}%"></div>
            </div>
          </div>
        </div>`;
    }).join('');
  }

  /* ── Render Batch Results ─────────────────────────────── */
  function renderBatchResults(data) {
    const batchResults = document.getElementById('batchResults');
    const batchSummary = document.getElementById('batchSummary');
    const batchList    = document.getElementById('batchList');
    if (!batchResults || !batchSummary || !batchList) return;

    batchResults.style.display = 'block';
    batchResults.scrollIntoView({ behavior: 'smooth', block: 'nearest' });

    const s = data.summary || {};
    const avgPct = Math.round((s.avg_fraud_probability || 0) * 100);

    batchSummary.innerHTML = `
      <div class="batch-stat"><div class="bs-val">${s.total || 0}</div><div class="bs-lbl">Total</div></div>
      <div class="batch-stat"><div class="bs-val text-danger">${s.fake || 0}</div><div class="bs-lbl">Fake</div></div>
      <div class="batch-stat"><div class="bs-val text-warning">${s.suspicious || 0}</div><div class="bs-lbl">Suspicious</div></div>
      <div class="batch-stat"><div class="bs-val text-success">${s.real || 0}</div><div class="bs-lbl">Real</div></div>
      <div class="batch-stat"><div class="bs-val">${avgPct}%</div><div class="bs-lbl">Avg Score</div></div>
    `;

    const results = data.results || [];
    batchList.innerHTML = results.map((r, i) => {
      if (r.error) return `<div class="batch-item"><span class="bi-idx">#${i+1}</span><span class="text-danger">Error: ${escHtml(r.error)}</span></div>`;
      const pred = (r.prediction || 'UNKNOWN').replace('SUSPICIOUS JOB', 'SUSPICIOUS');
      const prob = Math.round((r.fraud_probability || 0) * 100);
      const cls  = pred.includes('FAKE') ? 'bi-fake' : pred.includes('SUSPICIOUS') ? 'bi-suspicious' : 'bi-real';
      const col  = pred.includes('FAKE') ? '#ef4444' : pred.includes('SUSPICIOUS') ? '#f59e0b' : '#22c55e';
      const kws  = (r.suspicious_keywords || []).slice(0, 3).join(', ');
      return `
        <div class="batch-item ${cls}">
          <span class="bi-idx">#${i+1}</span>
          <div>
            <div class="bi-pred" style="color:${col}">${escHtml(pred)}</div>
            ${kws ? `<div class="bi-kws">${escHtml(kws)}</div>` : ''}
          </div>
          <span class="bi-score" style="color:${col}">${prob}%</span>
        </div>`;
    }).join('');
  }

  /* ── Helpers ──────────────────────────────────────────── */
  function showLoading(on) {
    if (loadingSpinner) loadingSpinner.style.display = on ? 'block' : 'none';
    if (resultsSection && on) resultsSection.style.display = 'none';
    const btns = document.querySelectorAll('.btn-scan');
    btns.forEach(b => { b.disabled = on; });
  }

  function verdictClass(pred) {
    if (pred.includes('FAKE'))       return 'verdict-fake';
    if (pred.includes('SUSPICIOUS')) return 'verdict-suspicious';
    if (pred.includes('REAL'))       return 'verdict-real';
    return 'verdict-unknown';
  }

  function verdictIcon(pred) {
    if (pred.includes('FAKE'))       return '<i class="fas fa-skull-crossbones text-danger"></i>';
    if (pred.includes('SUSPICIOUS')) return '<i class="fas fa-triangle-exclamation text-warning"></i>';
    if (pred.includes('REAL'))       return '<i class="fas fa-shield-check text-success"></i>';
    return '<i class="fas fa-question-circle text-secondary"></i>';
  }

  function fillClass(pct) {
    if (pct < 30) return 'fill-safe';
    if (pct < 60) return 'fill-suspicious';
    return 'fill-high';
  }

  function buildExplanation(data, probPct, kws) {
    const pred = (data.prediction || '').toUpperCase();
    let msg = '';
    if (pred.includes('FAKE'))       msg = `⚠️ HIGH RISK: This posting shows strong fraud indicators (${probPct}% probability).`;
    else if (pred.includes('SUSPICIOUS')) msg = `⚡ CAUTION: This posting has suspicious characteristics (${probPct}% probability).`;
    else                              msg = `✓ LIKELY SAFE: This posting appears legitimate (${probPct}% fraud probability).`;
    if (kws.length) msg += ` Detected ${kws.length} suspicious phrase(s): ${kws.slice(0, 4).join(', ')}.`;
    return msg;
  }

  function escHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function showToast(msg, type = 'info') {
    // Simple inline toast
    let container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.style.cssText = 'position:fixed;top:80px;right:20px;z-index:9999;display:flex;flex-direction:column;gap:8px;';
      document.body.appendChild(container);
    }
    const colors = { danger: '#ef4444', warning: '#f59e0b', success: '#22c55e', info: '#6366f1' };
    const toast = document.createElement('div');
    toast.style.cssText = `background:${colors[type]||colors.info};color:#fff;padding:12px 18px;border-radius:10px;font-size:.9rem;font-weight:600;box-shadow:0 4px 16px rgba(0,0,0,.4);max-width:320px;`;
    toast.textContent = msg;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 3500);
  }

});
