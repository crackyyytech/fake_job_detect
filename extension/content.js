/* JobGuard AI v2 — Content Script */
const _$ = (s,r=document)=>r.querySelector(s);
const _txt = el=>el?(el.textContent||"").replace(/\s+/g," ").trim():"";
const _first = (ss,r=document)=>{for(const s of ss){const t=_txt(_$(s,r));if(t)return t;}return "";};
const _pct = x=>`${Math.round((+x||0)*100)}%`;
const _esc = s=>String(s||"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");

function _throttle(fn,ms){let last=0,t=null;return(...a)=>{const now=Date.now(),rem=ms-(now-last);if(rem<=0){last=now;fn(...a);return;}if(!t)t=setTimeout(()=>{t=null;last=Date.now();fn(...a);},rem);};}

function _site(){const h=location.hostname;if(h.includes("linkedin"))return"linkedin";if(h.includes("indeed"))return"indeed";if(h.includes("glassdoor"))return"glassdoor";if(h.includes("naukri"))return"naukri";if(h.includes("monster"))return"monster";if(h.includes("ziprecruiter"))return"ziprecruiter";if(h.includes("upwork"))return"upwork";if(h.includes("freelancer"))return"freelancer";return"web";}

function _extract(){
  const s=_site();
  if(s==="linkedin")return{title:_first(["h1",".job-details-jobs-unified-top-card__job-title"]),company:_first([".job-details-jobs-unified-top-card__company-name a",".job-details-jobs-unified-top-card__company-name"]),salary:_first([".job-details-jobs-unified-top-card__job-insight span"]),description:_first([".jobs-description__content",".jobs-description-content__text","#job-details","article"])};
  if(s==="indeed")return{title:_first(["h1.jobsearch-JobInfoHeader-title","h1"]),company:_first(["[data-testid='inlineHeader-companyName']"]),salary:_first(["[data-testid='jobsearch-JobMetadataHeader-item']"]),description:_first(["#jobDescriptionText","[data-testid='jobDescriptionText']"])};
  if(s==="glassdoor")return{title:_first(["[data-test='job-title']","h1"]),company:_first(["[data-test='employer-name']"]),salary:_first(["[data-test='detailSalary']"]),description:_first(["[data-test='jobDescriptionContent']","article"])};
  if(s==="naukri")return{title:_first(["h1",".styles_jd-header-title__rZwM1"]),company:_first([".styles_jd-header-comp-name__MvqAI a"]),salary:_first([".styles_jd-header-salary__s3hkR"]),description:_first([".styles_JDC__dang-inner-html__h0K4t",".job-desc"])};
  if(s==="upwork")return{title:_first(["h1","[data-test='job-title']",".job-title"]),company:_first([".client-name","[data-test='client-name']"]),salary:_first([".budget","[data-test='budget']",".hourly-rate"]),description:_first(["[data-test='description']",".description","section.air3-card-section"])};
  if(s==="freelancer")return{title:_first(["h1.PageProjectViewLogout-header-title","h1"]),company:_first([".PageProjectViewLogout-employer-name",".employer-name"]),salary:_first([".PageProjectViewLogout-budget",".budget-box"]),description:_first(["p.PageProjectViewLogout-description",".project-description"])};
  return{title:_first(["h1"]),company:_first([".company","[class*='company']"]),salary:_first([".salary","[class*='salary']"]),description:_first(["article","main","#job-description",".job-description",".description"])};
}

function _fp(j){return[location.href,j.title,j.company,j.salary,(j.description||"").slice(0,300)].map(x=>(x||"").replace(/\s+/g," ").trim()).join("||");}

/* ── Styles ───────────────────────────────────────────────── */
function _injectStyles(){
  if(document.getElementById("_ajs_css"))return;
  const s=document.createElement("style");
  s.id="_ajs_css";
  s.textContent=`
#_ajs_banner{position:fixed;bottom:0;left:0;right:0;z-index:2147483647;font-family:system-ui,-apple-system,sans-serif;font-size:13px;transition:background .3s,border-color .3s;border-top:3px solid rgba(255,255,255,.15);}
#_ajs_banner.st-load{background:#1e293b;color:#94a3b8;border-top-color:#475569;}
#_ajs_banner.st-safe{background:linear-gradient(90deg,#052e16,#14532d);color:#bbf7d0;border-top-color:#22c55e;}
#_ajs_banner.st-warn{background:linear-gradient(90deg,#431407,#78350f);color:#fde68a;border-top-color:#f59e0b;}
#_ajs_banner.st-fake{background:linear-gradient(90deg,#450a0a,#7f1d1d);color:#fecaca;border-top-color:#ef4444;}
._ajs_row{display:flex;align-items:center;padding:9px 14px;gap:10px;}
._ajs_brand{font-weight:800;font-size:11px;letter-spacing:.5px;opacity:.7;white-space:nowrap;}
._ajs_verdict{font-weight:800;font-size:13px;white-space:nowrap;}
._ajs_score{font-weight:900;font-size:18px;min-width:44px;text-align:center;}
._ajs_signals{display:flex;gap:6px;flex:1;min-width:0;overflow:hidden;}
._ajs_sig{display:flex;flex-direction:column;align-items:center;gap:2px;min-width:44px;}
._ajs_sig_lbl{font-size:9px;opacity:.65;white-space:nowrap;}
._ajs_sig_bar{width:40px;height:4px;border-radius:999px;background:rgba(255,255,255,.15);overflow:hidden;}
._ajs_sig_fill{height:100%;border-radius:999px;}
._ajs_sig_fill.c-lo{background:#22c55e;}._ajs_sig_fill.c-md{background:#f59e0b;}._ajs_sig_fill.c-hi{background:#ef4444;}
._ajs_sig_pct{font-size:9px;font-weight:700;}
._ajs_kws{flex:1;min-width:0;font-size:11px;opacity:.8;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}
._ajs_btns{display:flex;gap:5px;flex-shrink:0;}
._ajs_btn{font-size:11px;font-weight:600;padding:4px 10px;border-radius:6px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);color:inherit;cursor:pointer;white-space:nowrap;}
._ajs_btn:hover{background:rgba(255,255,255,.22);}
._ajs_btn.close{padding:4px 8px;}
._ajs_modal_bg{position:fixed;inset:0;z-index:2147483646;background:rgba(0,0,0,.8);display:flex;align-items:center;justify-content:center;padding:16px;}
._ajs_modal{background:#0f172a;border:1px solid rgba(255,255,255,.12);border-radius:16px;padding:20px;max-width:780px;width:100%;max-height:88vh;overflow-y:auto;color:#e2e8f0;font-family:system-ui,-apple-system,sans-serif;font-size:13px;}
._ajs_mhdr{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;}
._ajs_mhdr h3{font-size:16px;font-weight:800;color:#fff;margin:0;}
._ajs_mgrid{display:grid;grid-template-columns:1fr 1fr;gap:14px;}
@media(max-width:560px){._ajs_mgrid{grid-template-columns:1fr;}}
._ajs_mpanel{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);border-radius:10px;padding:14px;}
._ajs_mpanel h4{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#64748b;margin:0 0 10px;}
._ajs_kv div{margin-bottom:6px;font-size:12px;}
._ajs_kv b{color:#fff;}
._ajs_tag{display:inline-block;background:rgba(239,68,68,.2);border:1px solid rgba(239,68,68,.4);color:#fca5a5;padding:2px 8px;border-radius:999px;font-size:11px;margin:2px;}
._ajs_sig_row{display:flex;align-items:center;gap:8px;margin-bottom:7px;}
._ajs_sig_row span:first-child{font-size:11px;color:#94a3b8;flex:1;}
._ajs_sig_mbar{width:80px;height:5px;border-radius:999px;background:rgba(255,255,255,.08);overflow:hidden;}
._ajs_sig_mfill{height:100%;border-radius:999px;}
._ajs_sig_mfill.c-lo{background:#22c55e;}._ajs_sig_mfill.c-md{background:#f59e0b;}._ajs_sig_mfill.c-hi{background:#ef4444;}
._ajs_sig_row b{font-size:11px;font-weight:700;color:#fff;min-width:30px;text-align:right;}
._ajs_hl{font-size:12px;line-height:1.6;max-height:160px;overflow-y:auto;padding:8px;border-radius:8px;background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.07);}
.ajs-mark{background:rgba(239,68,68,.3);color:#fca5a5;border-radius:3px;padding:0 2px;}
._ajs_meter_wrap{margin:10px 0;}
._ajs_meter{height:8px;border-radius:999px;background:rgba(255,255,255,.1);overflow:hidden;position:relative;}
._ajs_meter_fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#22c55e 0%,#f59e0b 50%,#ef4444 100%);background-size:300% 100%;transition:width .6s ease;}
._ajs_meter_fill.c-lo{background-position:0%;}._ajs_meter_fill.c-md{background-position:50%;}._ajs_meter_fill.c-hi{background-position:100%;}
._ajs_meter_lbls{display:flex;justify-content:space-between;font-size:10px;color:#64748b;margin-top:3px;}
  `;
  document.documentElement.appendChild(s);
}

/* ── Banner ───────────────────────────────────────────────── */
function _stateClass(pred,risk){
  const p=(pred||"").toUpperCase(),r=(risk||"").toUpperCase();
  if(p.includes("FAKE")||r.includes("HIGH"))return"st-fake";
  if(p.includes("SUSPICIOUS")||r.includes("SUSPICIOUS"))return"st-warn";
  if(p.includes("REAL")||r.includes("SAFE"))return"st-safe";
  return"st-load";
}

function _sigColor(p){return p<30?"c-lo":p<60?"c-md":"c-hi";}

function _buildSignalBars(signals){
  const defs=[
    {key:"keyword_anomaly",lbl:"Keywords",rk:"risk"},
    {key:"salary_outlier",lbl:"Salary",rk:"risk"},
    {key:"email_domain_risk",lbl:"Email",rk:"risk"},
    {key:"company_reputation",lbl:"Company",sk:"score",inv:true},
    {key:"text_anomaly",lbl:"Text",rk:"risk"},
  ];
  return defs.map(d=>{
    const sig=(signals||{})[d.key]||{};
    let r=0;
    if(d.rk)r=typeof sig[d.rk]==="number"?sig[d.rk]:0;
    else if(d.sk){const sc=typeof sig[d.sk]==="number"?sig[d.sk]:0.5;r=d.inv?(1-sc):sc;}
    const p=Math.round(r*100),c=_sigColor(p);
    return`<div class="_ajs_sig"><div class="_ajs_sig_lbl">${d.lbl}</div><div class="_ajs_sig_bar"><div class="_ajs_sig_fill ${c}" style="width:${p}%"></div></div><div class="_ajs_sig_pct">${p}%</div></div>`;
  }).join("");
}

function _ensureBanner(){
  let el=document.getElementById("_ajs_banner");
  if(el)return el;
  el=document.createElement("div");
  el.id="_ajs_banner";
  el.className="st-load";
  el.innerHTML=`<div class="_ajs_row">
    <div class="_ajs_brand">🛡 JOBGUARD AI</div>
    <div class="_ajs_verdict" id="_ajs_v">Scanning...</div>
    <div class="_ajs_score" id="_ajs_s">—</div>
    <div class="_ajs_signals" id="_ajs_sigs"></div>
    <div class="_ajs_kws" id="_ajs_kws"></div>
    <div class="_ajs_btns">
      <button class="_ajs_btn" id="_ajs_det">Details</button>
      <button class="_ajs_btn" id="_ajs_re">Rescan</button>
      <button class="_ajs_btn close" id="_ajs_x">✕</button>
    </div>
  </div>`;
  document.documentElement.appendChild(el);
  el.querySelector("#_ajs_x").onclick=()=>el.remove();
  el.querySelector("#_ajs_re").onclick=()=>{window.__ajs_fp=null;_scan();};
  el.querySelector("#_ajs_det").onclick=_openModal;
  return el;
}

function _renderResult(data){
  const el=_ensureBanner();
  const pred=(data.prediction||"UNKNOWN").replace("SUSPICIOUS JOB","SUSPICIOUS");
  const risk=data.risk_level||"UNKNOWN";
  const prob=typeof data.fraud_probability==="number"?data.fraud_probability:0;
  el.className=_stateClass(pred,risk);
  el.querySelector("#_ajs_v").textContent=pred;
  el.querySelector("#_ajs_s").textContent=_pct(prob);
  el.querySelector("#_ajs_sigs").innerHTML=_buildSignalBars(data.signals||{});
  const kws=(data.suspicious_keywords||[]).slice(0,4);
  el.querySelector("#_ajs_kws").textContent=kws.length?"⚑ "+kws.join(", "):"No scam keywords detected";
  chrome.storage.local.set({lastScan:{at:Date.now(),url:location.href,source:_site(),...data}});
}

function _renderLoading(){
  const el=_ensureBanner();
  el.className="st-load";
  el.querySelector("#_ajs_v").textContent="Analyzing...";
  el.querySelector("#_ajs_s").textContent="—";
  el.querySelector("#_ajs_sigs").innerHTML="";
  el.querySelector("#_ajs_kws").textContent="";
}

function _renderError(msg,offline){
  const el=_ensureBanner();
  el.className="st-load";
  el.querySelector("#_ajs_v").textContent=offline?"API Offline":"Scan Error";
  el.querySelector("#_ajs_s").textContent="—";
  el.querySelector("#_ajs_kws").textContent=msg||"";
}

/* ── Details Modal ────────────────────────────────────────── */
function _openModal(){
  document.getElementById("_ajs_modal_bg")?.remove();
  chrome.storage.local.get({lastScan:null},({lastScan:sc})=>{
    if(!sc)return;
    const prob=typeof sc.fraud_probability==="number"?sc.fraud_probability:0;
    const pred=(sc.prediction||"—").replace("SUSPICIOUS JOB","SUSPICIOUS");
    const sigDefs=[
      {key:"keyword_anomaly",lbl:"Keyword Risk",rk:"risk"},
      {key:"salary_outlier",lbl:"Salary Anomaly",rk:"risk"},
      {key:"email_domain_risk",lbl:"Email Domain",rk:"risk"},
      {key:"company_reputation",lbl:"Company Trust",sk:"score",inv:true},
      {key:"text_anomaly",lbl:"Text Style",rk:"risk"},
    ];
    const sigRows=sigDefs.map(d=>{
      const sig=(sc.signals||{})[d.key]||{};
      let r=0;
      if(d.rk)r=typeof sig[d.rk]==="number"?sig[d.rk]:0;
      else if(d.sk){const sv=typeof sig[d.sk]==="number"?sig[d.sk]:0.5;r=d.inv?(1-sv):sv;}
      const p=Math.round(r*100),c=_sigColor(p);
      const reasons=(sig.reasons||[]).slice(0,2).join(" · ")||"—";
      return`<div class="_ajs_sig_row"><span>${d.lbl}</span><div class="_ajs_sig_mbar"><div class="_ajs_sig_mfill ${c}" style="width:${p}%"></div></div><b>${p}%</b></div><div style="font-size:10px;color:#64748b;margin:-4px 0 8px 0;">${_esc(reasons)}</div>`;
    }).join("");
    const kwTags=(sc.suspicious_keywords||[]).map(k=>`<span class="_ajs_tag">${_esc(k)}</span>`).join("")||`<span style="color:#64748b;font-size:11px;">None detected</span>`;
    const hlHtml=sc.highlighted_description_html||`<span style="color:#64748b;">No highlight data.</span>`;
    const meterPct=Math.round(prob*100);
    const meterC=_sigColor(meterPct);

    const bg=document.createElement("div");
    bg.id="_ajs_modal_bg";
    bg.className="_ajs_modal_bg";
    bg.innerHTML=`<div class="_ajs_modal">
      <div class="_ajs_mhdr">
        <h3>🛡️ JobGuard AI — Scan Details</h3>
        <button class="_ajs_btn close" id="_ajs_mc">✕ Close</button>
      </div>
      <div class="_ajs_mgrid">
        <div class="_ajs_mpanel">
          <h4>Verdict</h4>
          <div class="_ajs_kv">
            <div><b>Prediction:</b> ${_esc(pred)}</div>
            <div><b>Risk Level:</b> ${_esc(sc.risk_level||"—")}</div>
            <div><b>ML Probability:</b> ${_pct(sc.ml_probability||0)}</div>
            <div><b>Confidence:</b> ${sc.confidence||0}%</div>
            <div><b>Model:</b> ${_esc(sc.model_name||"—")}</div>
          </div>
          <div class="_ajs_meter_wrap">
            <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px;"><span>Fraud Score</span><b>${meterPct}%</b></div>
            <div class="_ajs_meter"><div class="_ajs_meter_fill ${meterC}" style="width:${meterPct}%"></div></div>
            <div class="_ajs_meter_lbls"><span>Safe</span><span>Suspicious</span><span>High Risk</span></div>
          </div>
          <h4 style="margin-top:12px;">Suspicious Keywords</h4>
          <div>${kwTags}</div>
        </div>
        <div class="_ajs_mpanel">
          <h4>Signal Breakdown</h4>
          ${sigRows}
          <h4 style="margin-top:10px;">Highlighted Text</h4>
          <div class="_ajs_hl">${hlHtml}</div>
        </div>
      </div>
      <div style="margin-top:10px;font-size:10px;color:#475569;">
        Source: ${_esc(_site())} &nbsp;·&nbsp; ${_esc((sc.url||location.href).slice(0,90))}
      </div>
    </div>`;
    bg.addEventListener("click",e=>{if(e.target===bg)bg.remove();});
    bg.querySelector("#_ajs_mc").onclick=()=>bg.remove();
    document.documentElement.appendChild(bg);
  });
}

/* ── Core scan ────────────────────────────────────────────── */
async function _scan(){
  const job=_extract();
  if((job.description||"").length<50)return;
  const fp=_fp(job);
  if(fp===window.__ajs_fp)return;
  window.__ajs_fp=fp;
  _renderLoading();
  try{
    const resp=await chrome.runtime.sendMessage({type:"SCAN_JOB",payload:{...job,source:_site(),url:location.href}});
    if(!resp){_renderError("No response from background");return;}
    if(!resp.ok){_renderError(resp.error||"Scan failed",resp.offline);return;}
    _renderResult(resp.data);
  }catch(e){_renderError(String(e));}
}

/* ── SPA observer ─────────────────────────────────────────── */
const _debScan=_throttle(()=>_scan(),1800);

(()=>{
  _injectStyles();
  _debScan();
  setTimeout(_debScan,2500);
  setTimeout(_debScan,7000);

  // DOM mutation observer
  new MutationObserver(()=>_debScan()).observe(document.documentElement,{childList:true,subtree:true});

  // URL change (SPA)
  let _lastUrl=location.href;
  setInterval(()=>{
    if(location.href!==_lastUrl){_lastUrl=location.href;window.__ajs_fp=null;_debScan();}
  },800);
})();
