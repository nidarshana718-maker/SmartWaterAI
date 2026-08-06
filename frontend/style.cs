/* ---------------------------------------------------------------
   Design tokens
   ---------------------------------------------------------------
   Background:  #0A1F2B  (deep tide)
   Surface:     #10313D  (panel)
   Surface-2:   #163C48  (raised)
   Accent:      #4FD1C5  (guardian teal)
   Accent-2:    #1E7C82  (deep teal)
   Warn:        #F2B134  (amber)
   Danger:      #E85D4E  (coral red)
   Text:        #E8F1F2
   Text-muted:  #8FAAB0
------------------------------------------------------------------*/

:root{
  --bg:#0A1F2B;
  --surface:#10313D;
  --surface-2:#163C48;
  --accent:#4FD1C5;
  --accent-2:#1E7C82;
  --warn:#F2B134;
  --danger:#E85D4E;
  --text:#E8F1F2;
  --text-muted:#8FAAB0;
  --border:rgba(143,170,176,0.16);
}

*{ box-sizing:border-box; }

body{
  margin:0;
  background:
    radial-gradient(circle at 15% -10%, rgba(79,209,197,0.10), transparent 45%),
    radial-gradient(circle at 100% 0%, rgba(30,124,130,0.16), transparent 40%),
    var(--bg);
  color:var(--text);
  font-family:'Inter', system-ui, sans-serif;
  min-height:100vh;
}

h1,h2{ font-family:'Sora', system-ui, sans-serif; margin:0; }
.mono{ font-family:'JetBrains Mono', monospace; }

/* ---------------- Topbar ---------------- */
.topbar{
  display:flex;
  align-items:center;
  justify-content:space-between;
  padding:22px clamp(18px,4vw,48px);
  border-bottom:1px solid var(--border);
}
.brand{ display:flex; gap:14px; align-items:flex-start; }
.brand-mark{ color:var(--accent); margin-top:4px; }
.brand h1{ font-size:1.35rem; font-weight:700; letter-spacing:.2px; }
.ai-tag{
  font-size:.7rem;
  color:var(--bg);
  background:var(--accent);
  padding:2px 7px;
  border-radius:6px;
  vertical-align:middle;
  margin-left:4px;
  font-weight:700;
}
.tagline{ margin:4px 0 0; color:var(--text-muted); font-size:.88rem; }

.status{
  padding:8px 16px;
  border-radius:999px;
  font-size:.85rem;
  font-weight:600;
  border:1px solid var(--border);
  white-space:nowrap;
}
.status.ok{ color:var(--accent); background:rgba(79,209,197,0.10); border-color:rgba(79,209,197,0.35); }
.status.danger{ color:var(--danger); background:rgba(232,93,78,0.12); border-color:rgba(232,93,78,0.4); }

/* ---------------- Layout ---------------- */
.dashboard{
  padding:28px clamp(18px,4vw,48px) 10px;
  display:flex;
  flex-direction:column;
  gap:22px;
}

.card{
  background:linear-gradient(180deg, var(--surface), var(--surface-2));
  border:1px solid var(--border);
  border-radius:16px;
  padding:20px 22px;
}

.card-head{
  display:flex;
  justify-content:space-between;
  align-items:baseline;
  margin-bottom:14px;
  gap:10px;
  flex-wrap:wrap;
}
.card-head h2{ font-size:1rem; font-weight:600; }
.hint{ color:var(--text-muted); font-size:.78rem; }

/* ---------------- Metrics row ---------------- */
.metrics{
  display:grid;
  grid-template-columns:repeat(4, 1fr);
  gap:16px;
}
.metric{ display:flex; flex-direction:column; gap:6px; }
.metric-label{ color:var(--text-muted); font-size:.78rem; text-transform:uppercase; letter-spacing:.06em; }
.metric-value{ font-family:'JetBrains Mono', monospace; font-size:1.7rem; font-weight:700; color:var(--accent); }
.metric-sub{ color:var(--text-muted); font-size:.78rem; }

/* ---------------- Mid grid: chart + tank ---------------- */
.mid-grid{
  display:grid;
  grid-template-columns:2fr 1fr;
  gap:18px;
}

.tank-wrap{
  display:flex;
  align-items:center;
  justify-content:center;
  gap:22px;
  flex-wrap:wrap;
}
.tank-svg{ width:110px; height:200px; }
.tank-outline{ fill:rgba(255,255,255,0.03); stroke:var(--border); stroke-width:1.5; }
.tank-value{ font-family:'JetBrains Mono', monospace; font-size:2rem; font-weight:700; color:var(--accent); display:block; }
.tank-readout{ text-align:center; }

/* ---------------- Bottom grid: alerts + predictor ---------------- */
.bottom-grid{
  display:grid;
  grid-template-columns:1.4fr 1fr;
  gap:18px;
}

.alert-list{ list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:10px; max-height:220px; overflow-y:auto; }
.alert-list li{
  padding:10px 12px;
  border-radius:10px;
  font-size:.86rem;
  line-height:1.4;
  border-left:3px solid var(--border);
  background:rgba(255,255,255,0.02);
}
.alert-list li strong{ display:block; font-size:.72rem; letter-spacing:.05em; text-transform:uppercase; margin-bottom:2px; }
.alert-list li.high{ border-left-color:var(--danger); }
.alert-list li.high strong{ color:var(--danger); }
.alert-list li.medium{ border-left-color:var(--warn); }
.alert-list li.medium strong{ color:var(--warn); }
.alert-list li.no-alert{ color:var(--text-muted); border-left-color:var(--accent); }

.predict-copy{ color:var(--text-muted); font-size:.86rem; margin:0 0 14px; }
.predict-controls{ display:flex; align-items:center; gap:12px; margin-bottom:16px; }
.predict-controls input[type="range"]{ flex:1; accent-color:var(--accent); }
.predict-result{ display:flex; flex-direction:column; gap:4px; }

/* ---------------- Footer ---------------- */
.footer{
  text-align:center;
  color:var(--text-muted);
  font-size:.78rem;
  padding:26px 0 34px;
}

/* ---------------- Responsive ---------------- */
@media (max-width: 900px){
  .metrics{ grid-template-columns:repeat(2,1fr); }
  .mid-grid, .bottom-grid{ grid-template-columns:1fr; }
}

/* ---------------- Accessibility ---------------- */
a:focus-visible, button:focus-visible, input:focus-visible{
  outline:2px solid var(--accent);
  outline-offset:2px;
}
@media (prefers-reduced-motion: reduce){
  * { animation-duration: 0.001ms !important; transition-duration: 0.001ms !important; }
}