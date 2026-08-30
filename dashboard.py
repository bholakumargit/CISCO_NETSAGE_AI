import csv, json, html, webbrowser
from pathlib import Path
from collections import Counter
from ai import diagnose

ROOT = Path(__file__).resolve().parent


def load_csv(name):
    with open(ROOT / name, encoding='utf-8') as f:
        return list(csv.DictReader(f))

cases = load_csv('cases.csv')
reviews = load_csv('responsible_ai_log.csv')

# Guardrails for the project requirement.
if len(cases) != 30:
    raise ValueError(f'Expected exactly 30 cases, found {len(cases)}')

reviewed = len(reviews)
accepted = sum(r['status'].strip().lower() == 'accepted' for r in reviews)
edited = sum(r['status'].strip().lower() == 'edited' for r in reviews)
rejected = sum(r['status'].strip().lower() == 'rejected' for r in reviews)
agreement = (accepted / reviewed * 100) if reviewed else 0

issue_counts = Counter(c['issue_type'] for c in cases)
sev_counts = Counter(c['severity'] for c in cases)
layer_counts = Counter(c['osi_layer'] for c in cases)

CASE_JSON = {c['case_id']: c for c in cases}
DIAG_JSON = {c['case_id']: diagnose(c) for c in cases}
REVIEW_JSON = reviews


def esc(v):
    return html.escape(str(v))


def badge(value):
    cls = {'Critical':'critical','High':'high','Medium':'medium','Low':'low'}.get(value, 'neutral')
    return f'<span class="badge {cls}">{esc(value)}</span>'


def bars(counter, colour_class='blue'):
    maxv = max(counter.values()) if counter else 1
    out=[]
    for label, value in sorted(counter.items(), key=lambda x: (-x[1], x[0])):
        pct=value/maxv*100
        out.append(f'''<div class="bar-row"><div class="bar-label"><span>{esc(label)}</span><b>{value}</b></div><div class="bar-track"><div class="bar-fill {colour_class}" style="width:{pct:.1f}%"></div></div></div>''')
    return ''.join(out)


def case_rows():
    out=[]
    for c in cases:
        out.append(f'''<tr class="case-row" data-case="{esc(c['case_id'])}" onclick="showCase('{esc(c['case_id'])}')">
          <td><strong class="case-id">{esc(c['case_id'])}</strong></td>
          <td>{esc(c['issue_type'])}</td>
          <td>{esc(c['symptom'])}</td>
          <td>{esc(c['osi_layer'])}</td>
          <td>{esc(c['concept'])}</td>
          <td>{badge(c['severity'])}</td>
        </tr>''')
    return ''.join(out)


def review_rows():
    out=[]
    for r in reviews:
        status=r['status'].strip()
        cls=status.lower()
        out.append(f'''<tr><td><strong>{esc(r['case_id'])}</strong></td><td>{esc(r['reviewer'])}</td><td><span class="review-status {cls}">{esc(status)}</span></td><td>{esc(r['ai_diagnosis'])}</td><td>{esc(r['human_correction'])}</td><td>{esc(r['reason'])}</td></tr>''')
    return ''.join(out)

HTML=f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NetSage AI — Network Troubleshooting</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{{--bg:#f6f7fb;--surface:#fff;--surface2:#f0f4ff;--text:#172033;--muted:#64748b;--line:#dce3ef;--primary:#5b4bdb;--primary2:#7c3aed;--cyan:#0891b2;--green:#059669;--orange:#d97706;--red:#dc2626;--shadow:0 8px 24px rgba(31,41,55,.07)}}
*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:Inter,sans-serif;background:var(--bg);color:var(--text);min-height:100vh}}button,select{{font:inherit}}
header{{background:linear-gradient(135deg,#4338ca,#6d5ce7 55%,#0891b2);color:#fff;padding:25px 42px;display:flex;align-items:center;justify-content:space-between;gap:24px;box-shadow:0 8px 28px rgba(67,56,202,.22)}}
.brand{{display:flex;align-items:center;gap:15px}}.logo{{width:48px;height:48px;border-radius:15px;background:rgba(255,255,255,.16);display:grid;place-items:center;font-size:25px}}h1{{font-size:1.65rem;font-weight:800}}.subtitle{{color:#e0e7ff;font-size:.86rem;margin-top:4px}}
nav{{display:flex;gap:8px;flex-wrap:wrap}}nav button{{border:1px solid rgba(255,255,255,.24);background:rgba(255,255,255,.1);color:#fff;padding:10px 17px;border-radius:10px;cursor:pointer;font-weight:600;transition:.2s}}nav button:hover,nav button.active{{background:#fff;color:#4338ca}}
main{{max-width:1420px;margin:auto;padding:28px 24px 50px}}.page{{display:none}}.page.active{{display:block}}
.banner{{background:#fff7ed;border:1px solid #fed7aa;color:#9a3412;border-radius:12px;padding:14px 18px;margin-bottom:22px;display:flex;gap:10px;align-items:center;font-size:.88rem;box-shadow:var(--shadow)}}
.metrics{{display:grid;grid-template-columns:repeat(5,minmax(150px,1fr));gap:15px;margin-bottom:24px}}.metric{{background:var(--surface);border:1px solid var(--line);border-radius:15px;padding:20px;text-align:center;box-shadow:var(--shadow)}}.metric .value{{font-size:2.15rem;font-weight:800;color:var(--primary)}}.metric .label{{font-size:.72rem;text-transform:uppercase;letter-spacing:.7px;color:var(--muted);margin-top:5px}}
.grid3{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}.card{{background:var(--surface);border:1px solid var(--line);border-radius:15px;padding:22px;box-shadow:var(--shadow);margin-bottom:20px}}.card h2,.card h3{{margin-bottom:15px}}.card h2{{font-size:1.2rem}}.card h3{{font-size:1rem}}
.bar-row{{margin:0 0 12px}}.bar-label{{display:flex;justify-content:space-between;font-size:.8rem;margin-bottom:5px}}.bar-label b{{color:var(--primary)}}.bar-track{{height:9px;background:#e8ecf5;border-radius:99px;overflow:hidden}}.bar-fill{{height:100%;border-radius:99px}}.bar-fill.blue{{background:linear-gradient(90deg,#5b4bdb,#06b6d4)}}.bar-fill.orange{{background:linear-gradient(90deg,#f59e0b,#f97316)}}.bar-fill.green{{background:linear-gradient(90deg,#10b981,#14b8a6)}}
.badge{{display:inline-block;border-radius:999px;padding:4px 10px;color:#fff;font-size:.72rem;font-weight:700}}.critical{{background:#dc2626}}.high{{background:#ea580c}}.medium{{background:#d97706}}.low{{background:#059669}}.neutral{{background:#64748b}}
.table-wrap{{overflow:auto}}table{{width:100%;border-collapse:collapse;font-size:.82rem}}th{{background:#eef2ff;color:#4f46e5;text-align:left;padding:12px 13px;font-size:.7rem;text-transform:uppercase;letter-spacing:.6px;white-space:nowrap}}td{{padding:12px 13px;border-bottom:1px solid #e7ebf2;vertical-align:top}}.case-row{{cursor:pointer}}.case-row:hover{{background:#f5f3ff}}.case-id{{color:var(--primary)}}
.toolbar{{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-bottom:16px}}select{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:11px 13px;color:var(--text);min-width:230px}}.action{{background:var(--primary);color:#fff;border:0;border-radius:10px;padding:11px 18px;font-weight:700;cursor:pointer}}.action:hover{{background:#4938c5}}
.diagnose-layout{{display:grid;grid-template-columns:330px 1fr;gap:20px}}.case-list{{max-height:660px;overflow:auto}}.case-option{{width:100%;text-align:left;background:#fff;border:1px solid var(--line);padding:12px;border-radius:9px;margin-bottom:8px;cursor:pointer}}.case-option:hover,.case-option.selected{{border-color:#8b7cf0;background:#f5f3ff}}.result-grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}.result-box{{background:#f8fafc;border:1px solid #e4e9f2;border-radius:11px;padding:15px}}.result-box.full{{grid-column:1/-1}}.result-box label{{display:block;font-size:.7rem;text-transform:uppercase;color:var(--muted);font-weight:700;margin-bottom:6px}}.result-box p,.result-box li{{font-size:.86rem;line-height:1.6}}.confidence{{font-weight:800;color:var(--green);text-transform:uppercase}}
.review-status{{font-size:.72rem;font-weight:800;padding:4px 9px;border-radius:999px}}.review-status.accepted{{color:#047857;background:#d1fae5}}.review-status.edited{{color:#92400e;background:#fef3c7}}.review-status.rejected{{color:#991b1b;background:#fee2e2}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:18px}}.kpi{{background:linear-gradient(135deg,#eef2ff,#ecfeff);border:1px solid #dbe4f3;border-radius:12px;padding:17px}}.kpi b{{font-size:1.6rem;color:var(--primary)}}.kpi span{{display:block;color:var(--muted);font-size:.75rem;margin-top:4px}}
.small{{font-size:.78rem;color:var(--muted);line-height:1.6}}footer{{text-align:center;color:#94a3b8;font-size:.75rem;padding:18px}}
@media(max-width:1000px){{.metrics{{grid-template-columns:repeat(2,1fr)}}.grid3{{grid-template-columns:1fr}}.diagnose-layout{{grid-template-columns:1fr}}header{{align-items:flex-start;flex-direction:column}}}}@media(max-width:600px){{main{{padding:18px 12px}}.metrics{{grid-template-columns:1fr}}.result-grid,.kpis{{grid-template-columns:1fr}}}}
</style></head>
<body>
<header><div class="brand"><div class="logo">✦</div><div><h1>NetSage AI</h1><div class="subtitle">Cisco Lab Network Troubleshooting Assistant</div></div></div>
<nav><button class="nav active" data-page="dashboard" onclick="openPage('dashboard')">📊 Dashboard</button><button class="nav" data-page="diagnose" onclick="openPage('diagnose')">🧠 Diagnose</button><button class="nav" data-page="responsible" onclick="openPage('responsible')">🛡 Responsible AI</button></nav></header>
<main>
<section id="dashboard" class="page active">
<div class="banner">⚠️ <strong>Human review required:</strong> AI recommendations must be reviewed and approved before any network configuration change is applied.</div>
<div class="metrics"><div class="metric"><div class="value">{len(cases)}</div><div class="label">Total Cases</div></div><div class="metric"><div class="value">{sum(sev_counts.get(x,0) for x in ('High','Critical'))}</div><div class="label">High / Critical</div></div><div class="metric"><div class="value">{len(issue_counts)}</div><div class="label">Issue Types</div></div><div class="metric"><div class="value">{edited+rejected}</div><div class="label">AI Corrections</div></div><div class="metric"><div class="value">{agreement:.0f}%</div><div class="label">AI–Human Agreement</div></div></div>
<div class="grid3"><div class="card"><h3>Cases by Issue Type</h3>{bars(issue_counts,'blue')}</div><div class="card"><h3>Severity Distribution</h3>{bars(sev_counts,'orange')}</div><div class="card"><h3>OSI Layer Distribution</h3>{bars(layer_counts,'green')}</div></div>
<div class="card"><h2>Case Explorer</h2><p class="small" style="margin-bottom:14px">Click any case to inspect its symptom, evidence, expected fault and severity.</p><div class="table-wrap"><table><thead><tr><th>ID</th><th>Type</th><th>Symptom</th><th>OSI</th><th>Concept</th><th>Severity</th></tr></thead><tbody>{case_rows()}</tbody></table></div></div>
</section>

<section id="diagnose" class="page">
<div class="banner">🧠 <strong>AI Diagnosis:</strong> Select a case to view the rule-based diagnosis, evidence, next diagnostic command and proposed fix. Human approval remains mandatory.</div>
<div class="diagnose-layout"><div class="card"><h2>Select Case</h2><div class="case-list">{''.join(f'<button class="case-option" id="opt-{c["case_id"]}" onclick="selectCase(\'{c["case_id"]}\')"><strong>{c["case_id"]}</strong> — {esc(c["issue_type"])}</button>' for c in cases)}</div></div>
<div class="card"><h2 id="diag-title">Diagnosis</h2><div id="diag-empty" class="small">Choose a case from the left to view the diagnosis.</div><div id="diag-result" style="display:none"><div class="result-grid"><div class="result-box"><label>Root Cause</label><p id="d-root"></p></div><div class="result-box"><label>Confidence</label><p id="d-conf" class="confidence"></p></div><div class="result-box"><label>OSI Layer</label><p id="d-osi"></p></div><div class="result-box"><label>Next Diagnostic Command</label><p><code id="d-cmd"></code></p></div><div class="result-box full"><label>Evidence Used</label><p id="d-evidence"></p></div><div class="result-box full"><label>Recommended Fix Steps</label><ol id="d-fix"></ol></div><div class="result-box full"><label>Safety</label><p>Human review: <strong>REQUIRED</strong>. Do not apply configuration changes automatically.</p></div></div></div></div></div>
</section>

<section id="responsible" class="page">
<div class="banner">🛡 <strong>Responsible AI:</strong> Review records are stored separately and are used to track when a human accepts, edits or rejects an AI diagnosis.</div>
<div class="kpis"><div class="kpi"><b>{reviewed}</b><span>Reviewed Cases</span></div><div class="kpi"><b>{accepted}</b><span>Accepted</span></div><div class="kpi"><b>{edited+rejected}</b><span>Edited / Rejected</span></div></div>
<div class="card"><h2>Review Policy</h2><p class="small">A reviewer checks the AI diagnosis against the supplied network evidence. Accepted means no correction was needed. Edited means the diagnosis was useful but required refinement. Rejected means the diagnosis was not acceptable. Any proposed configuration change requires human approval.</p></div>
<div class="card"><h2>Human Review Log</h2><div class="table-wrap"><table><thead><tr><th>Case</th><th>Reviewer</th><th>Status</th><th>AI Diagnosis</th><th>Human Correction</th><th>Reason</th></tr></thead><tbody>{review_rows()}</tbody></table></div></div>
</section>
</main><footer>NetSage AI • 30-case Cisco troubleshooting dataset • Rule-based AI assistance • Human-in-the-loop safety</footer>

<div id="modal" style="display:none;position:fixed;inset:0;background:rgba(15,23,42,.55);align-items:center;justify-content:center;padding:20px;z-index:50" onclick="if(event.target===this)this.style.display='none'"><div class="card" style="max-width:700px;width:100%;max-height:85vh;overflow:auto"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:15px"><h2 id="m-title">Case</h2><button onclick="document.getElementById('modal').style.display='none'" style="border:0;background:#eef2ff;border-radius:8px;padding:7px 11px;cursor:pointer">✕</button></div><div class="result-grid"><div class="result-box full"><label>Symptom</label><p id="m-symptom"></p></div><div class="result-box full"><label>Evidence</label><p id="m-evidence"></p></div><div class="result-box"><label>Expected Fault</label><p id="m-fault"></p></div><div class="result-box"><label>OSI Layer</label><p id="m-osi"></p></div><div class="result-box"><label>Concept</label><p id="m-concept"></p></div><div class="result-box"><label>Severity</label><p id="m-sev"></p></div></div></div></div>
<script>
const CASES={json.dumps(CASE_JSON)}; const DIAG={json.dumps(DIAG_JSON)};
function openPage(id){{document.querySelectorAll('.page').forEach(p=>p.classList.remove('active'));document.getElementById(id).classList.add('active');document.querySelectorAll('.nav').forEach(b=>b.classList.toggle('active',b.dataset.page===id));window.scrollTo(0,0)}}
function showCase(id){{const c=CASES[id];document.getElementById('m-title').textContent=id+' — '+c.issue_type;document.getElementById('m-symptom').textContent=c.symptom;document.getElementById('m-evidence').textContent=c.evidence;document.getElementById('m-fault').textContent=c.expected_fault;document.getElementById('m-osi').textContent=c.osi_layer;document.getElementById('m-concept').textContent=c.concept;document.getElementById('m-sev').textContent=c.severity;document.getElementById('modal').style.display='flex'}}
function selectCase(id){{document.querySelectorAll('.case-option').forEach(b=>b.classList.remove('selected'));document.getElementById('opt-'+id).classList.add('selected');const c=CASES[id],d=DIAG[id];document.getElementById('diag-empty').style.display='none';document.getElementById('diag-result').style.display='block';document.getElementById('diag-title').textContent=id+' — '+c.issue_type+' Diagnosis';document.getElementById('d-root').textContent=d.root_cause;document.getElementById('d-conf').textContent=d.confidence;document.getElementById('d-osi').textContent=d.osi_layer;document.getElementById('d-cmd').textContent=d.next_command;document.getElementById('d-evidence').textContent=d.evidence.join(' ');document.getElementById('d-fix').innerHTML=d.fix_steps.map(x=>'<li>'+x+'</li>').join('')}}
</script></body></html>'''

out=ROOT/'dashboard.html'
out.write_text(HTML,encoding='utf-8')
print(f'Generated {out} with {len(cases)} cases, {reviewed} reviews and {agreement:.1f}% agreement.')
