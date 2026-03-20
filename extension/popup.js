/* JobGuard AI v2 — Popup */
const DEFAULT_API = "http://localhost:5000";

const $id = id => document.getElementById(id);
const clamp = x => Math.max(0, Math.min(1, typeof x === "number" && !isNaN(x) ? x : 0));
const esc = s => String(s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");

function sigColor(p){ return p < 30 ? "c-lo" : p < 60 ? "c-md" : "c-hi"; }

/* ── API ping ─────────────────────────────────────────────── */
async function ping() {
  const dot = $id("apiDot");
  try {
    const r = await chrome.runtime.sendMessage({ type: "PING" });
    dot.className = "api-dot " + (r?.ok ? "online" : "offline");
    dot.title = r?.ok
      ? `API Online · Model: ${r.model_loaded ? "Loaded ✓" : "Rule-only"}`
      : `API Offline: ${r?.error || "unreachable"}`;
  } catch {
    dot.className = "api-dot offline";
    dot.title = "API unreachable";
  }
}

/* ── Render result ────────────────────────────────────────── */
function render(scan) {
  const empty  = $id("emptyState");
  const card   = $id("resultCard");

  if (!scan) {
    empty.style.display = "";
    card.style.display  = "none";
    return;
  }

  empty.style.display = "none";
  card.style.display  = "";

  const prob = clamp(scan.fraud_probability);
  const pct  = Math.round(prob * 100);
  const pred = (scan.prediction || "UNKNOWN").replace("SUSPICIOUS JOB", "SUSPICIOUS");
  const risk = scan.risk_level || "UNKNOWN";

  // Verdict
  const vRow = $id("verdictRow");
  vRow.className = "verdict " + (pred.includes("FAKE") ? "v-fake" : pred.includes("SUSPICIOUS") ? "v-warn" : pred.includes("REAL") ? "v-safe" : "");
  $id("verdictIcon").textContent  = pred.includes("FAKE") ? "⚠️" : pred.includes("SUSPICIOUS") ? "⚡" : pred.includes("REAL") ? "✅" : "❓";
  $id("verdictLabel").textContent = pred;
  $id("verdictRisk").textContent  = risk;
  $id("verdictScore").textContent = pct + "%";

  // Meter
  const fill = $id("meterFill");
  fill.style.width = pct + "%";
  fill.className = "meter-fill " + sigColor(pct);

  // Signals
  const sigDefs = [
    { key: "keyword_anomaly",    lbl: "Keyword Risk",   rk: "risk" },
    { key: "salary_outlier",     lbl: "Salary Anomaly", rk: "risk" },
    { key: "email_domain_risk",  lbl: "Email Domain",   rk: "risk" },
    { key: "company_reputation", lbl: "Company Trust",  sk: "score", inv: true },
    { key: "text_anomaly",       lbl: "Text Style",     rk: "risk" },
  ];
  const signals = scan.signals || {};
  $id("signals").innerHTML = sigDefs.map(d => {
    const sig = signals[d.key] || {};
    let r = 0;
    if (d.rk) r = typeof sig[d.rk] === "number" ? sig[d.rk] : 0;
    else if (d.sk) { const sv = typeof sig[d.sk] === "number" ? sig[d.sk] : 0.5; r = d.inv ? (1 - sv) : sv; }
    const p = Math.round(r * 100), c = sigColor(p);
    return `<div class="sig-row">
      <span class="sig-lbl">${d.lbl}</span>
      <div class="sig-bar"><div class="sig-fill ${c}" style="width:${p}%"></div></div>
      <span class="sig-pct">${p}%</span>
    </div>`;
  }).join("");

  // Keywords
  const kws = Array.isArray(scan.suspicious_keywords) ? scan.suspicious_keywords.slice(0, 12) : [];
  $id("kws").innerHTML = kws.length
    ? kws.map(k => `<span class="kw">${esc(k)}</span>`).join("")
    : `<span class="kw-none">No suspicious keywords detected</span>`;

  // Highlighted text
  const hlWrap = $id("hlWrap");
  const hlBox  = $id("hlBox");
  if (scan.highlighted_description_html) {
    hlWrap.style.display = "";
    hlBox.innerHTML = scan.highlighted_description_html;
  } else {
    hlWrap.style.display = "none";
  }

  // Footer
  $id("metaModel").textContent = "Model: " + (scan.model_name || "ML");
  $id("metaTime").textContent  = scan.at ? new Date(scan.at).toLocaleTimeString() : "—";
  $id("metaUrl").textContent   = scan.url ? scan.url.slice(0, 70) : "";
}

/* ── Settings toggle ──────────────────────────────────────── */
let settingsOpen = false;
function toggleSettings() {
  settingsOpen = !settingsOpen;
  $id("settingsPanel").style.display = settingsOpen ? "" : "none";
}

async function saveSettings() {
  const val = ($id("apiUrl").value || "").trim() || DEFAULT_API;
  await chrome.storage.sync.set({ apiBaseUrl: val });
  $id("statusMsg").textContent = "Saved ✓";
  setTimeout(() => { $id("statusMsg").textContent = ""; }, 1500);
  ping();
}

/* ── Rescan ───────────────────────────────────────────────── */
async function rescan() {
  $id("statusMsg") && ($id("statusMsg").textContent = "Rescanning...");
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id) return;
  try {
    await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => { window.__ajs_fp = null; }
    });
    setTimeout(async () => {
      const { lastScan } = await chrome.storage.local.get({ lastScan: null });
      render(lastScan);
    }, 3000);
  } catch (e) {
    console.warn("Rescan failed:", e);
  }
}

/* ── Init ─────────────────────────────────────────────────── */
document.addEventListener("DOMContentLoaded", async () => {
  // Load saved URL
  const { apiBaseUrl } = await chrome.storage.sync.get({ apiBaseUrl: DEFAULT_API });
  $id("apiUrl").value = apiBaseUrl;

  // Load last scan
  const { lastScan } = await chrome.storage.local.get({ lastScan: null });
  render(lastScan);

  // Ping
  ping();

  // Wire buttons
  $id("settingsBtn").addEventListener("click", toggleSettings);
  $id("saveBtn").addEventListener("click", saveSettings);
  $id("openDashBtn").addEventListener("click", async () => {
    const { apiBaseUrl: base } = await chrome.storage.sync.get({ apiBaseUrl: DEFAULT_API });
    chrome.tabs.create({ url: base + "/dashboard" });
  });
  $id("rescanBtn")?.addEventListener("click", rescan);
  $id("rescanBtn2")?.addEventListener("click", rescan);
});
