/**
 * JobGuard AI — Background Service Worker
 * Handles API communication for content scripts and popup.
 */

const DEFAULT_API_BASE = "http://localhost:5000";

async function getApiBase() {
  const { apiBaseUrl } = await chrome.storage.sync.get({ apiBaseUrl: DEFAULT_API_BASE });
  return (apiBaseUrl || DEFAULT_API_BASE).replace(/\/$/, "");
}

/* ── Message handler ──────────────────────────────────────── */
chrome.runtime.onMessage.addListener((msg, _sender, sendResponse) => {
  if (msg.type === "SCAN_JOB") {
    handleScanJob(msg.payload).then(sendResponse).catch(err =>
      sendResponse({ ok: false, offline: true, error: String(err) })
    );
    return true; // async
  }

  if (msg.type === "PING") {
    handlePing().then(sendResponse).catch(() =>
      sendResponse({ ok: false, error: "unreachable" })
    );
    return true;
  }

  // Legacy compat (popup older versions)
  if (msg.action === "scanJob") {
    handleScanJob(msg.data).then(r => sendResponse({ success: r.ok, data: r.data, error: r.error }))
      .catch(err => sendResponse({ success: false, error: String(err) }));
    return true;
  }
});

async function handleScanJob(payload) {
  const base = await getApiBase();
  try {
    const resp = await fetch(`${base}/scan-job`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!resp.ok) {
      const err = await resp.json().catch(() => ({}));
      return { ok: false, error: err.error || `HTTP ${resp.status}` };
    }
    const data = await resp.json();
    // Persist last scan for popup
    await chrome.storage.local.set({
      lastScan: { at: Date.now(), url: payload?.url || "", source: payload?.source || "web", ...data }
    });
    // Update badge on sender tab
    updateBadge(data.risk_level);
    return { ok: true, data };
  } catch (e) {
    return { ok: false, offline: true, error: String(e) };
  }
}

async function handlePing() {
  const base = await getApiBase();
  try {
    const resp = await fetch(`${base}/api/health`, { signal: AbortSignal.timeout(4000) });
    if (!resp.ok) return { ok: false, error: `HTTP ${resp.status}` };
    const d = await resp.json();
    return { ok: true, model_loaded: d.model_loaded };
  } catch (e) {
    return { ok: false, error: String(e) };
  }
}

function updateBadge(riskLevel) {
  const map = {
    "SAFE":          { text: "✓", color: "#22c55e" },
    "SUSPICIOUS":    { text: "!",  color: "#f59e0b" },
    "HIGH SCAM RISK":{ text: "⚠",  color: "#ef4444" },
  };
  const b = map[riskLevel] || { text: "", color: "#6b7280" };
  chrome.action.setBadgeText({ text: b.text });
  chrome.action.setBadgeBackgroundColor({ color: b.color });
}

/* ── Install handler ──────────────────────────────────────── */
chrome.runtime.onInstalled.addListener(({ reason }) => {
  if (reason === "install") {
    chrome.storage.sync.set({ apiBaseUrl: DEFAULT_API_BASE, autoScan: true });
  }
});
