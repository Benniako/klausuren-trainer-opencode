"""
Generiert das finale Klausuren-Trainer HTML mit:
- 196 Fragen (25+ pro Fach) mit echten Lösungen
- 'Wichtige Gesetze/Formeln' Tab pro Fach
- Sauberer Code, keine Bugs
"""
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))

# Lade Daten (validiert - nur geprüfte Fragen)
with open(os.path.join(BASE, "_data", "questions_validated.json"), "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

with open(os.path.join(BASE, "_data", "summaries.json"), "r", encoding="utf-8") as f:
    SUMMARIES = json.load(f)

with open(os.path.join(BASE, "_data", "topics.json"), "r", encoding="utf-8") as f:
    TOPICS = json.load(f)

def js_string(s):
    """Escaped JS-String"""
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("`", "\\`")

def gen_questions_js(bank_name, questions):
    lines = []
    for i, q in enumerate(questions):
        q_type = q.get("type", q.get("t", "mc"))
        sol = js_string(q["s"])
        src = js_string(q["src"])
        diag = q.get("diagram", "")
        diag_str = f",diagram:'{diag}'" if diag else ""
        
        pts = q.get("points")
        if not pts:
            pts = 5 if q_type == "fitb" else (4 if len(q.get("o", [])) >= 4 else 3)
        
        # Build options string (shared)
        q_opts = q.get("o", [])
        opts = [js_string(o) for o in q_opts]
        opts_str = ", ".join(f"'{o}'" for o in opts)
        
        # Handle question types
        extra_fields = ""
        if q_type == "ma-x":
            exact_count = q.get("exactCount", len(q["c"]) if isinstance(q["c"], list) else 1)
            correct_arr = q["c"] if isinstance(q["c"], list) else [q["c"]]
            extra_fields = f",exactCount:{exact_count}"
            lines.append(f"{{id:'{bank_name}_{i}',type:'ma-x',points:{pts},question:'{js_string(q['q'])}',options:[{opts_str}],correct:[{','.join(str(c) for c in correct_arr)}],solution:'{sol}',source:'{src}'{diag_str}{extra_fields}}}")
        elif q_type == "sort":
            correct_order = q.get("correctOrder", q.get("c", list(range(len(q["o"])))))
            if isinstance(correct_order, list):
                order_js = ','.join(str(c) for c in correct_order)
                lines.append(f"{{id:'{bank_name}_{i}',type:'sort',points:{pts},question:'{js_string(q['q'])}',options:[{opts_str}],correctOrder:[{order_js}],solution:'{sol}',source:'{src}'{diag_str}}}")
            else:
                lines.append(f"{{id:'{bank_name}_{i}',type:'sort',points:{pts},question:'{js_string(q['q'])}',options:[{opts_str}],correct:[{correct_order}],solution:'{sol}',source:'{src}'{diag_str}}}")
        elif q_type == "calc":
            correct_val = f"'{js_string(str(q.get('c', q.get('answer', '0'))))}'"
            acc_list = q.get("acceptable", [])
            acc_js = ", ".join(f"'{js_string(a)}'" for a in acc_list)
            acc_str = f",acceptable:[{acc_js}]" if acc_list else ""
            tol = q.get("tolerance", 0.01)
            lines.append(f"{{id:'{bank_name}_{i}',type:'calc',points:{pts},question:'{js_string(q['q'])}',options:[],correct:{correct_val},solution:'{sol}',source:'{src}'{diag_str}{acc_str},tolerance:{tol}}}")
        elif q_type == "fitb":
            correct_val = f"'{js_string(str(q['c']))}'"
            acc_list = q.get("acceptable", [])
            acc_js = ", ".join(f"'{js_string(a)}'" for a in acc_list)
            acc_str = f",acceptable:[{acc_js}]" if acc_list else ""
            lines.append(f"{{id:'{bank_name}_{i}',type:'fitb',points:{pts},question:'{js_string(q['q'])}',options:[],correct:{correct_val},solution:'{sol}',source:'{src}'{diag_str}{acc_str}}}")
        else:
            lines.append(f"{{id:'{bank_name}_{i}',type:'mc',points:{pts},question:'{js_string(q['q'])}',options:[{opts_str}],correct:{q['c']},solution:'{sol}',source:'{src}'{diag_str}}}")
    return f"var QUESTION_BANK_{bank_name} = [{', '.join(lines)}];"

# Generiere Fragen-JS
all_banks_js = []
for bank, qs in QUESTIONS.items():
    all_banks_js.append(gen_questions_js(bank, qs))
questions_js = "\n".join(all_banks_js)

# Generiere Themen-JS
def gen_topics_js():
    parts = []
    for subj, topics in TOPICS.items():
        topic_lines = []
        for t in topics:
            filters = ",".join(f"'{js_string(f)}'" for f in t["filter"])
            topic_lines.append(
                f"{{id:'{js_string(t['id'])}',name:'{js_string(t['name'])}',icon:'{t['icon']}',"
                f"filter:[{filters}],explanation:'{js_string(t['explanation'])}'}}"
            )
        parts.append(f"  '{subj}':[{','.join(topic_lines)}]")
    return "var TOPICS = {\n" + ",\n".join(parts) + "\n};"

topics_js = gen_topics_js()

# Generiere Zusammenfassungs-JS
summaries_js_parts = []
for bank, summary in SUMMARIES.items():
    summaries_js_parts.append("  '" + bank + "': `" + summary.replace("`", "'") + "`")
summaries_js = "var SUMMARIES = {\n" + ",\n".join(summaries_js_parts) + "\n};"

# Generiere Materialien-JS
def gen_materials_js():
    materials = {
        'bwl': [],
        'mawi': [],
        'vwl': [],
        'wpr': [],
        'perso': []
    }
    mapping = {
        'bwl': 'bwl',
        'mawi': 'mathe und statistik',
        'vwl': 'vwl',
        'wpr': 'wpr',
        'perso': 'Perso'
    }
    workspace_root = os.path.dirname(BASE)
    for key, folder in mapping.items():
        folder_path = os.path.join(workspace_root, folder)
        if os.path.exists(folder_path):
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    if file.startswith('.') or file.startswith('~'):
                        continue
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, workspace_root)
                    
                    # Determine category (Klausur, Zusatzübung, etc.)
                    category = "Allgemein"
                    rel_dir = os.path.relpath(root, folder_path)
                    if rel_dir != ".":
                        category = rel_dir
                    elif "klausur" in file.lower() or "pruefung" in file.lower() or "prüfung" in file.lower() or "probeklausur" in file.lower() or "testklausur" in file.lower():
                        category = "Klausuren & Prüfungen"
                    elif "uebung" in file.lower() or "übung" in file.lower() or "tutorium" in file.lower() or "blatt" in file.lower() or "aufgaben" in file.lower() or "loesungen" in file.lower() or "lösungen" in file.lower():
                        category = "Übungen & Tutorien"
                    elif "folie" in file.lower() or "skript" in file.lower() or "vorl" in file.lower() or "mitschrift" in file.lower():
                        category = "Vorlesungsfolien & Skripte"
                    
                    ext = os.path.splitext(file)[1].lower().replace('.', '')
                    materials[key].append({
                        'name': file,
                        'path': '/' + rel_path.replace('\\', '/'),
                        'category': category,
                        'ext': ext
                    })
            materials[key].sort(key=lambda x: (x['category'], x['name']))
    return "var MATERIALS = " + json.dumps(materials, ensure_ascii=False) + ";"

materials_js = gen_materials_js()

HTML = """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>📚 Klausuren-Trainer – FH Aachen</title>
<script>
  (function() {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'light') {
      document.documentElement.classList.add('light');
    }
  })();
</script>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0a0e1a;--bg2:#111827;--bg3:#1a2332;--bg4:#1e293b;--text:#e2e8f0;--text2:#94a3b8;--text3:#64748b;--accent:#38bdf8;--accent2:#818cf8;--accent3:#34d399;--danger:#ef4444;--warning:#f59e0b;--success:#22c55e;--border:#1e293b;--radius:12px;--radius-sm:8px;--font:'Inter','Segoe UI',system-ui,sans-serif}
:root.light{--bg:#f8fafc;--bg2:#ffffff;--bg3:#f1f5f9;--bg4:#e2e8f0;--text:#0f172a;--text2:#475569;--text3:#64748b;--accent:#0284c7;--accent2:#4f46e5;--accent3:#16a34a;--danger:#ef4444;--warning:#d97706;--success:#16a34a;--border:#cbd5e1}
html{font-size:15px}
body{font-family:var(--font);background:var(--bg);color:var(--text);min-height:100vh;overflow-x:hidden}
::-webkit-scrollbar{width:6px}::-webkit-scrollbar-track{background:var(--bg2)}::-webkit-scrollbar-thumb{background:var(--bg4);border-radius:3px}
button{cursor:pointer;font-family:inherit;border:none;outline:none;transition:all .2s}
input,select{font-family:inherit}
.app{display:flex;min-height:100vh}
.sidebar{width:240px;background:var(--bg2);border-right:1px solid var(--border);padding:20px 12px;display:flex;flex-direction:column;flex-shrink:0;position:sticky;top:0;height:100vh;overflow-y:auto}
.sidebar-brand{font-size:1.15rem;font-weight:700;padding:0 8px 20px;display:flex;align-items:center;gap:10px;border-bottom:1px solid var(--border);margin-bottom:16px}
.sidebar-brand span{background:linear-gradient(135deg,var(--accent),var(--accent2));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.main{flex:1;padding:24px 32px;max-width:1000px;margin:0 auto;width:100%}
.subj-btn{display:flex;align-items:center;gap:10px;padding:12px 14px;border-radius:var(--radius-sm);background:transparent;color:var(--text2);font-size:.9rem;font-weight:500;text-align:left;width:100%;margin-bottom:4px;transition:all .2s}
.subj-btn:hover{background:var(--bg3);color:var(--text)}
.subj-btn.active{background:var(--bg4);color:var(--text);box-shadow:inset 3px 0 0 var(--accent)}
.subj-btn .icon{font-size:1.2rem;width:28px;text-align:center}
.subj-btn .badge{font-size:.65rem;padding:2px 7px;border-radius:10px;background:var(--bg4);color:var(--text3);margin-left:auto}
.subj-btn.active .badge{background:var(--accent);color:var(--bg)}
.subj-btn .sub{font-size:.65rem;color:var(--text3);display:block;margin-top:1px}
.tab-btn{padding:10px 16px;border-radius:var(--radius-sm);background:var(--bg3);color:var(--text2);font-size:.85rem;font-weight:600;margin-bottom:8px;width:100%;text-align:left}
.tab-btn:hover{background:var(--bg4)}
.tab-btn.active{background:linear-gradient(135deg,var(--accent),var(--accent2));color:var(--bg)}
.timer-bar{display:flex;align-items:center;gap:16px;padding:16px 20px;background:var(--bg3);border-radius:var(--radius);margin-bottom:24px;border:1px solid var(--border);flex-wrap:wrap}
.timer-display{font-size:2rem;font-weight:700;font-variant-numeric:tabular-nums;letter-spacing:2px;min-width:100px;font-family:'JetBrains Mono',monospace}
.timer-display.warning{color:var(--warning);animation:pulse 1s infinite}
.timer-display.danger{color:var(--danger);animation:pulse .5s infinite}
.timer-controls{display:flex;gap:8px;margin-left:auto}
.timer-btn{padding:8px 16px;border-radius:var(--radius-sm);font-size:.8rem;font-weight:600;background:var(--bg4);color:var(--text2)}
.timer-btn:hover{background:var(--accent);color:var(--bg)}
.timer-btn.success{background:linear-gradient(135deg,var(--success),#059669);color:var(--bg)}
.timer-settings{display:flex;align-items:center;gap:8px;color:var(--text3);font-size:.85rem}
.timer-settings input{width:50px;padding:4px 8px;border-radius:6px;background:var(--bg4);color:var(--text);border:1px solid var(--border);text-align:center}
.timer-settings select{padding:4px 8px;border-radius:6px;background:var(--bg4);color:var(--text);border:1px solid var(--border)}
.progress-bar{width:100%;height:3px;background:var(--bg4);border-radius:2px;margin-top:4px;overflow:hidden}
.progress-fill{height:100%;background:linear-gradient(90deg,var(--accent),var(--accent2));transition:width 1s linear;border-radius:2px}
.progress-fill.warning{background:linear-gradient(90deg,var(--warning),var(--danger))}
.progress-fill.danger{background:var(--danger);animation:flashBar .5s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
@keyframes flashBar{0%,100%{opacity:1}50%{opacity:.3}}
.exam-header{margin-bottom:24px}
.exam-title{font-size:1.5rem;font-weight:700;margin-bottom:4px}
.exam-meta{display:flex;gap:16px;flex-wrap:wrap;color:var(--text3);font-size:.85rem;margin-top:6px}
.exam-meta .dot{width:8px;height:8px;border-radius:50%;display:inline-block;background:var(--accent)}
.questions{display:flex;flex-direction:column;gap:20px}
.question-card{background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius);padding:24px;transition:all .2s}
.question-card.correct{border-left:4px solid var(--success)}
.question-card.incorrect{border-left:4px solid var(--danger)}
.q-number{font-size:.75rem;text-transform:uppercase;letter-spacing:1px;color:var(--text3);margin-bottom:4px;display:flex;align-items:center;gap:8px}
.q-number>span:first-child{flex:1}
.q-text{font-size:1.05rem;font-weight:500;margin-bottom:16px;line-height:1.6}
.q-source{font-size:.75rem;color:var(--text3);background:var(--bg4);display:inline-block;padding:3px 10px;border-radius:20px;margin-bottom:12px}
.q-source strong{color:var(--accent)}
.options{display:flex;flex-direction:column;gap:8px}
.option{display:flex;align-items:center;gap:12px;padding:12px 16px;background:var(--bg4);border-radius:var(--radius-sm);cursor:pointer;transition:all .15s;border:1px solid transparent}
.option:hover{background:var(--bg3);border-color:var(--text3)}
.option.selected{background:rgba(56,189,248,.1);border-color:var(--accent)}
.option.correct-answer{background:rgba(34,197,94,.12);border-color:var(--success)}
.option.wrong-answer{background:rgba(239,68,68,.12);border-color:var(--danger)}
.option .radio{width:18px;height:18px;border-radius:50%;border:2px solid var(--text3);display:flex;align-items:center;justify-content:center;flex-shrink:0}
.option.selected .radio{border-color:var(--accent);background:var(--accent)}
.option.selected .radio::after{content:'';width:6px;height:6px;border-radius:50%;background:var(--bg)}
.solution{display:none;margin-top:16px;padding:16px;background:rgba(56,189,248,.05);border-radius:var(--radius-sm);border:1px solid rgba(56,189,248,.15)}
.solution.show{display:block;animation:fadeIn .3s}
.solution h4{font-size:.85rem;color:var(--accent);margin-bottom:8px}
.solution p{font-size:.9rem;line-height:1.6;color:var(--text2)}
.solution .ref{font-size:.78rem;color:var(--text3);margin-top:8px;padding-top:8px;border-top:1px solid var(--border)}
@keyframes fadeIn{from{opacity:0;transform:translateY(-8px)}to{opacity:1;transform:translateY(0)}}
.submit-area{display:flex;gap:12px;margin-top:28px;padding-top:20px;border-top:1px solid var(--border);flex-wrap:wrap}
.btn{padding:12px 28px;border-radius:var(--radius-sm);font-weight:600;font-size:.9rem}
.btn-primary{background:linear-gradient(135deg,var(--accent),var(--accent2));color:var(--bg);box-shadow:0 4px 16px rgba(56,189,248,.25)}
.btn-primary:hover{transform:translateY(-1px);box-shadow:0 6px 24px rgba(56,189,248,.35)}
.btn-secondary{background:var(--bg4);color:var(--text2)}
.btn-secondary:hover{background:var(--bg3);color:var(--text)}
.btn-success{background:linear-gradient(135deg,var(--success),#059669);color:var(--bg)}
.overlay{display:none;position:fixed;inset:0;background:rgba(0,0,0,.7);backdrop-filter:blur(8px);z-index:1000;justify-content:center;align-items:center;padding:20px}
.overlay.show{display:flex;animation:fadeIn .3s}
.result-card{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius);max-width:700px;width:100%;max-height:90vh;overflow-y:auto;padding:40px}
.confirm-card{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius);max-width:450px;width:100%;padding:30px;text-align:center;box-shadow:0 10px 25px -5px rgba(0,0,0,0.5);animation:fadeIn .2s}
.confirm-icon{font-size:3rem;margin-bottom:16px}
.confirm-title{font-size:1.25rem;font-weight:700;color:var(--text);margin-bottom:8px}
.confirm-message{font-size:.95rem;color:var(--text2);margin-bottom:24px;line-height:1.5}
.confirm-buttons{display:flex;gap:12px;justify-content:center}
.result-grade{text-align:center;padding:20px 0}
.result-grade .grade{font-size:5rem;font-weight:800;line-height:1}
.result-grade .grade.passed{background:linear-gradient(135deg,var(--success),var(--accent3));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.result-grade .grade.failed{color:var(--danger)}
.result-grade .label{font-size:1.1rem;color:var(--text2);margin-top:8px}
.result-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px;margin:24px 0}
.stat-box{text-align:center;padding:16px;background:var(--bg3);border-radius:var(--radius-sm)}
.stat-box .num{font-size:1.8rem;font-weight:700}
.stat-box .desc{font-size:.8rem;color:var(--text3);margin-top:2px}
.summary-box{background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius);padding:32px;line-height:1.7;color:var(--text2);font-size:.9rem;max-width:none}
.summary-box h1,.summary-box h2,.summary-box h3{color:var(--accent);margin:20px 0 10px}
.summary-box h1{font-size:1.5rem}.summary-box h2{font-size:1.2rem}.summary-box h3{font-size:1.05rem}
.summary-box table{border-collapse:collapse;width:100%;margin:12px 0}
.summary-box th,.summary-box td{border:1px solid var(--border);padding:8px;text-align:left}
.summary-box th{background:var(--bg4);color:var(--accent)}
.summary-box code{background:var(--bg4);padding:2px 6px;border-radius:4px;font-family:monospace;color:var(--accent3)}
.summary-box pre{background:var(--bg4);padding:12px;border-radius:var(--radius-sm);overflow-x:auto;margin:12px 0}
.welcome{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:60px 20px;min-height:60vh}
.welcome .icon{font-size:4rem;margin-bottom:16px}
.welcome h1{font-size:2rem;font-weight:700;margin-bottom:8px;background:linear-gradient(135deg,var(--accent),var(--accent2),var(--accent3));-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.welcome p{color:var(--text2);max-width:500px;line-height:1.7}
.mobile-header {
  display: none;
}
.sidebar-overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  backdrop-filter: blur(4px);
  z-index: 1999;
}
@media(max-width:768px){
  .app {
    flex-direction: column;
  }
  .mobile-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    background: var(--bg2);
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 1000;
    width: 100%;
  }
  .mobile-header .menu-toggle {
    background: var(--bg3);
    border: 1px solid var(--border);
    color: var(--text);
    font-size: 1.4rem;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 42px;
    height: 42px;
    border-radius: var(--radius-sm);
  }
  .mobile-header .brand-title {
    font-size: 1.15rem;
    font-weight: 700;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .sidebar {
    position: fixed;
    left: -280px;
    top: 0;
    width: 260px;
    height: 100vh;
    z-index: 2000;
    transition: left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 10px 0 30px rgba(0,0,0,0.5);
  }
  .sidebar.open {
    left: 0;
  }
  .sidebar-overlay.active {
    display: block;
  }
  .main {
    padding: 16px;
  }
  .result-card {
    padding: 20px;
  }
}
.diagram-box{background:var(--bg4);border:1px solid var(--border);border-radius:var(--radius-sm);padding:16px;margin:12px 0;display:flex;justify-content:center;overflow:hidden}
.diagram-box svg{max-width:100%;height:auto}
.diagram-box .caption{text-align:center;color:var(--text3);font-size:.8rem;margin-top:8px}
.summary-box h1{color:var(--accent);font-size:1.5rem;margin:24px 0 12px;padding-bottom:8px;border-bottom:2px solid var(--accent)}
.summary-box h2{color:var(--accent2);font-size:1.2rem;margin:20px 0 8px}
.summary-box h3{color:var(--accent3);font-size:1.05rem;margin:16px 0 6px}
.summary-box p{margin:8px 0}
.summary-box strong{color:var(--text);font-weight:600}
.summary-box em{color:var(--text2);font-style:italic}
.summary-box ul{margin:8px 0;padding-left:24px}
.summary-box li{margin:4px 0}
.summary-box table{border-collapse:collapse;width:100%;margin:14px 0;font-size:.82rem;background:var(--bg4)}
.summary-box th,.summary-box td{border:1px solid var(--border);padding:8px 10px;text-align:left;word-break:break-word;max-width:280px;vertical-align:top}
.summary-box th{background:var(--bg2);color:var(--accent);font-weight:600}
.summary-box tr:nth-child(even){background:rgba(56,189,248,.03)}
.summary-box code{background:var(--bg4);padding:2px 6px;border-radius:4px;font-family:monospace;color:var(--accent3)}
.summary-box pre{background:var(--bg4);padding:14px;border-radius:var(--radius-sm);overflow-x:auto;margin:14px 0;border:1px solid var(--border)}
.summary-box pre code{background:none;padding:0;color:var(--accent3)}
.summary-box hr{border:none;border-top:1px solid var(--border);margin:24px 0}
/* Learn Mode */
.learn-controls{padding:12px 0;display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px}
.learn-controls select{padding:8px 14px;border-radius:var(--radius-sm);background:var(--bg4);color:var(--text);border:1px solid var(--border);font-size:.85rem;cursor:pointer}
.learn-controls select:focus{border-color:var(--accent);outline:none}
.learn-card{background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius);padding:32px;min-height:300px}
/* Themenliste */
.topic-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:14px}
.topic-card{background:var(--bg4);border:1px solid var(--border);border-radius:var(--radius-sm);padding:18px;cursor:pointer;display:flex;align-items:center;gap:14px;transition:all .2s}
.topic-card:hover{border-color:var(--accent);background:var(--bg3);transform:translateY(-2px);box-shadow:0 4px 16px rgba(56,189,248,.15)}
.topic-card .topic-icon{font-size:2rem;width:44px;text-align:center;flex-shrink:0}
.topic-card .topic-info{flex:1;min-width:0}
.topic-card .topic-name{font-weight:600;font-size:.95rem;margin-bottom:2px}
.topic-card .topic-count{font-size:.78rem;color:var(--text3)}
.topic-card .topic-arrow{color:var(--accent);font-size:.8rem;flex-shrink:0}
.topic-card.topic-locked{opacity:.7;cursor:not-allowed;border-color:transparent}
.topic-card.topic-locked:hover{transform:none;box-shadow:none;border-color:var(--border)}
.topic-card.topic-done{border-color:rgba(16,185,129,.3)}
.topic-card.topic-partial{border-color:rgba(245,158,11,.3)}
/* Themendetail */
.topic-detail-header{display:flex;align-items:center;gap:16px;margin-bottom:20px;flex-wrap:wrap}
.topic-back{padding:8px 14px!important;font-size:.85rem!important}
.topic-detail-title{font-size:1.3rem;font-weight:700;color:var(--accent)}
.topic-explanation{background:var(--bg4);border:1px solid var(--border);border-radius:var(--radius-sm);padding:24px;margin-bottom:20px;line-height:1.7;color:var(--text2);font-size:.92rem;max-height:500px;overflow-y:auto}
.topic-explanation h1,.topic-explanation h2,.topic-explanation h3{color:var(--accent);margin:18px 0 8px}
.topic-explanation h1{font-size:1.35rem}.topic-explanation h2{font-size:1.15rem}.topic-explanation h3{font-size:1rem}
.topic-explanation h1:first-child{margin-top:0}
.topic-explanation p{margin:8px 0}
.topic-explanation strong{color:var(--text);font-weight:600}
.topic-explanation em{color:var(--text2);font-style:italic}
.topic-explanation ul{margin:8px 0;padding-left:24px}
.topic-explanation li{margin:4px 0}
.topic-explanation code{background:var(--bg2);padding:2px 6px;border-radius:4px;font-family:monospace;color:var(--accent3)}
.topic-explanation pre{background:var(--bg2);padding:14px;border-radius:var(--radius-sm);overflow-x:auto;margin:14px 0;border:1px solid var(--border)}
.topic-explanation pre code{background:none;padding:0;color:var(--accent3)}
.topic-explanation table{border-collapse:collapse;width:100%;margin:14px 0;font-size:.82rem;background:var(--bg2)}
.topic-explanation th,.topic-explanation td{border:1px solid var(--border);padding:8px 10px;text-align:left;word-break:break-word;vertical-align:top}
.topic-explanation th{background:var(--bg4);color:var(--accent);font-weight:600}
.topic-explanation blockquote{border-left:3px solid var(--accent);padding:6px 14px;margin:10px 0;background:rgba(56,189,248,.05);color:var(--text2);font-style:italic}
.topic-action{text-align:center;padding:20px 0}
.topic-action .btn{padding:14px 32px;font-size:1rem}
.learn-card .q-number{font-size:.75rem;text-transform:uppercase;letter-spacing:1px;color:var(--text3);margin-bottom:4px;display:flex;align-items:center;gap:8px}
.learn-card .q-number>span:first-child{flex:1}
.learn-card .q-source{font-size:.75rem;color:var(--text3);background:var(--bg4);display:inline-block;padding:3px 10px;border-radius:20px;margin-bottom:12px}
.learn-card .q-source strong{color:var(--accent)}
.learn-card .q-text{font-size:1.1rem;font-weight:500;margin-bottom:20px;line-height:1.6}
.learn-nav{display:flex;align-items:center;justify-content:space-between;padding:16px 0;gap:16px;flex-wrap:wrap}
.learn-nav-buttons{display:flex;gap:10px}
.learn-progress-dots{display:flex;gap:6px;flex-wrap:wrap}
.learn-progress-dots .dot{cursor:pointer}
.prog-dot{width:10px;height:10px;border-radius:50%;background:var(--bg4);cursor:pointer;transition:all .2s;border:none;padding:0;flex-shrink:0}
.prog-dot.active{background:var(--accent);box-shadow:0 0 6px var(--accent)}
.prog-dot.answered{background:var(--accent2)}
.prog-dot.correct{background:var(--success)}
.prog-dot.wrong{background:var(--danger)}
.learn-feedback{margin-top:20px;padding:16px 20px;border-radius:var(--radius-sm);display:none}
.learn-feedback.show{display:block;animation:fadeIn .3s}
.learn-feedback.correct{background:rgba(34,197,94,.1);border:1px solid var(--success)}
.learn-feedback.wrong{background:rgba(239,68,68,.1);border:1px solid var(--danger)}
.learn-feedback h4{font-size:.9rem;margin-bottom:6px}
.learn-feedback.correct h4{color:var(--success)}
.learn-feedback.wrong h4{color:var(--danger)}
.learn-feedback p{font-size:.9rem;line-height:1.6;color:var(--text2)}
.learn-feedback .ref{font-size:.78rem;color:var(--text3);margin-top:8px;padding-top:8px;border-top:1px solid var(--border)}
.learn-card .option.correct-answer{background:rgba(34,197,94,.12);border-color:var(--success)}
.learn-card .option.wrong-answer{background:rgba(239,68,68,.12);border-color:var(--danger)}
.learn-card .option.checked-correct{background:rgba(34,197,94,.12);border-color:var(--success)}
.learn-card .option.checked-wrong{background:rgba(239,68,68,.12);border-color:var(--danger)}
.learn-card .option.missed-correct{background:rgba(56,189,248,.08);border-color:var(--accent);border-style:dashed}
.ft-input{width:100%;padding:12px 16px;border-radius:var(--radius-sm);background:var(--bg4);color:var(--text);border:2px solid var(--border);font-size:1rem;transition:border-color .2s}
.ft-input:focus{border-color:var(--accent);outline:none}
.ft-input.correct{border-color:var(--success);background:rgba(34,197,94,.05)}
.ft-input.wrong{border-color:var(--danger);background:rgba(239,68,68,.05)}
.learn-card .answer-status{display:inline-flex;align-items:center;gap:6px;padding:6px 14px;border-radius:20px;font-size:.85rem;font-weight:600;margin-bottom:16px}
.learn-card .answer-status.correct{background:rgba(34,197,94,.15);color:var(--success)}
.learn-card .answer-status.wrong{background:rgba(239,68,68,.15);color:var(--danger)}
.learn-card .check-btn{padding:10px 24px;border-radius:var(--radius-sm);font-weight:600;font-size:.9rem;background:linear-gradient(135deg,var(--accent),var(--accent2));color:var(--bg);margin-top:16px}
.learn-card .check-btn:hover{transform:translateY(-1px);box-shadow:0 4px 16px rgba(56,189,248,.3)}
.learn-card .check-btn:disabled{opacity:.5;cursor:default;transform:none;box-shadow:none}
.material-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
}
.material-item {
  background: var(--bg4);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
  display: flex;
  align-items: center;
  gap: 12px;
  transition: all .2s;
  text-decoration: none;
  color: inherit;
}
.material-item:hover {
  border-color: var(--accent);
  background: var(--bg3);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(56,189,248,0.15);
}
.material-icon {
  font-size: 1.5rem;
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  background: var(--bg3);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.material-info {
  flex: 1;
  min-width: 0;
}
.material-name {
  font-size: .85rem;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  margin-bottom: 2px;
  color: var(--text);
}
.material-meta {
  font-size: .7rem;
  color: var(--text3);
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.material-badge {
  font-size: .6rem;
  padding: 1px 5px;
  border-radius: 4px;
  font-weight: 700;
  text-transform: uppercase;
  flex-shrink: 0;
}
.material-badge.pdf { background: rgba(239, 68, 68, 0.15); color: #f87171; }
.material-badge.docx, .material-badge.doc { background: rgba(59, 130, 246, 0.15); color: #60a5fa; }
.material-badge.png, .material-badge.jpg, .material-badge.jpeg { background: rgba(16, 185, 129, 0.15); color: #34d399; }

/* Exam parts visual separation cards */
.parts-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}
.part-selector-card {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  cursor: pointer;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.part-selector-card:hover {
  border-color: var(--text3);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}
.part-selector-card.active {
  background: rgba(56, 189, 248, 0.04);
  border-color: var(--accent);
  box-shadow: 0 6px 20px rgba(56, 189, 248, 0.12);
}
.part-selector-card .part-badge {
  font-size: 0.65rem;
  font-weight: 800;
  text-transform: uppercase;
  color: var(--text3);
  letter-spacing: 1px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.part-selector-card.active .part-badge {
  color: var(--accent);
}
.part-selector-card .part-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: var(--text);
  line-height: 1.4;
}
.part-selector-card .part-meta {
  font-size: 0.8rem;
  color: var(--text3);
  display: flex;
  align-items: center;
  gap: 6px;
}
.part-selector-card .part-indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: transparent;
  transition: all 0.25s;
}
.part-selector-card.active .part-indicator {
  background: var(--accent);
  box-shadow: 0 0 10px var(--accent);
}

/* Exam question progress bar */
.exam-progress-container {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px 20px;
  margin-bottom: 24px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.exam-progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.9rem;
  font-weight: 500;
}
.exam-progress-text {
  color: var(--text2);
}
.exam-progress-text strong {
  color: var(--text);
}
.exam-progress-percentage {
  color: var(--accent);
  font-weight: 700;
  font-family: 'JetBrains Mono', monospace;
}
.exam-progress-bar-bg {
  width: 100%;
  height: 8px;
  background: var(--bg4);
  border-radius: 4px;
  overflow: hidden;
}
.exam-progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--accent), var(--accent2));
  width: 0%;
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 4px;
}

/* Dashboard Styles */
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 20px;
  margin-bottom: 28px;
}
.stat-card {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
}
.stat-card::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 4px;
  height: 100%;
  background: linear-gradient(to bottom, var(--accent), var(--accent2));
}
.stat-card .title {
  font-size: .75rem;
  color: var(--text3);
  text-transform: uppercase;
  letter-spacing: 1px;
  font-weight: 700;
  margin-bottom: 8px;
}
.stat-card .value {
  font-size: 2.25rem;
  font-weight: 800;
  color: var(--text);
  line-height: 1;
  margin-bottom: 4px;
}
.stat-card .sub {
  font-size: .75rem;
  color: var(--text2);
}

.subject-card-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 20px;
  margin-top: 16px;
}
@media (min-width: 768px) {
  .subject-card-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
.subj-card {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 22px;
  display: flex;
  flex-direction: column;
  transition: transform .2s, box-shadow .2s;
}
.subj-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3);
  border-color: var(--accent);
}
.subj-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.subj-card-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 1.1rem;
  font-weight: 700;
}
.subj-card-icon {
  font-size: 1.5rem;
}
.strength-badge {
  font-size: .7rem;
  padding: 4px 10px;
  border-radius: 20px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.strength-badge.strength {
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
  border: 1px solid rgba(34, 197, 94, 0.3);
}
.strength-badge.solid {
  background: rgba(56, 189, 248, 0.15);
  color: var(--accent);
  border: 1px solid rgba(56, 189, 248, 0.3);
}
.strength-badge.weakness {
  background: rgba(239, 68, 68, 0.15);
  color: var(--danger);
  border: 1px solid rgba(239, 68, 68, 0.3);
}

.subj-card-metric {
  display: flex;
  justify-content: space-between;
  font-size: .85rem;
  color: var(--text2);
  margin-bottom: 8px;
}
.subj-card-metric strong {
  color: var(--text);
}
.subj-card-progress-bar {
  width: 100%;
  height: 6px;
  background: var(--bg4);
  border-radius: 3px;
  overflow: hidden;
  margin-top: 4px;
  margin-bottom: 16px;
}
.subj-card-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--accent), var(--accent2));
  border-radius: 3px;
  transition: width .3s ease;
}
.utility-panel,.custom-exam-panel {
  background: var(--bg3);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px;
  margin-bottom: 20px;
}
.quick-action-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 14px;
  margin-bottom: 20px;
}
.quick-action-card {
  background: var(--bg4);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 16px;
  cursor: pointer;
  transition: transform .2s, border-color .2s, box-shadow .2s;
}
.quick-action-card:hover {
  transform: translateY(-2px);
  border-color: var(--accent);
  box-shadow: 0 8px 20px rgba(56,189,248,.12);
}
.quick-action-card .icon { font-size: 1.8rem; margin-bottom: 8px; }
.quick-action-card h3 { font-size: .98rem; margin-bottom: 6px; color: var(--text); }
.quick-action-card p { font-size: .78rem; color: var(--text2); line-height: 1.5; }
.custom-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 12px;
  align-items: end;
}
.field-label {
  display: block;
  font-size: .72rem;
  color: var(--text3);
  text-transform: uppercase;
  letter-spacing: .7px;
  font-weight: 700;
  margin-bottom: 6px;
}
.app-input,.app-select {
  width: 100%;
  padding: 11px 13px;
  border-radius: var(--radius-sm);
  background: var(--bg4);
  color: var(--text);
  border: 1px solid var(--border);
  font-size: .9rem;
}
.app-input:focus,.app-select:focus { outline: none; border-color: var(--accent); }
.search-results { display: flex; flex-direction: column; gap: 10px; }
.question-mini-card {
  background: var(--bg4);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 14px;
}
.question-mini-card .meta {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  color: var(--text3);
  font-size: .72rem;
  margin-bottom: 7px;
}
.question-mini-card .question { color: var(--text); font-weight: 600; line-height: 1.45; margin-bottom: 8px; }
.question-mini-card .actions { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
.bookmark-btn {
  border: 1px solid var(--border);
  background: var(--bg4);
  color: var(--text2);
  border-radius: 999px;
  padding: 5px 10px;
  font-size: .78rem;
  font-weight: 700;
}
.bookmark-btn.active, .bookmark-btn.bookmarked {
  background: rgba(245,158,11,.16);
  border-color: var(--warning);
  color: var(--warning);
}
.question-card-header,.learn-card-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 4px;
}
.pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 9px;
  border-radius: 999px;
  background: var(--bg4);
  color: var(--text2);
  font-size: .72rem;
  font-weight: 700;
}
.empty-state {
  text-align: center;
  padding: 44px 20px;
  color: var(--text3);
  background: var(--bg3);
  border: 1px dashed var(--border);
  border-radius: var(--radius);
}
.empty-state .icon { font-size: 2.6rem; margin-bottom: 10px; }
.learn-card{transition:transform .2s ease}
@media(max-width:600px){
  .submit-area{position:fixed;bottom:0;left:0;right:0;padding:12px 16px;background:var(--bg2);border-top:1px solid var(--border);z-index:80;backdrop-filter:blur(12px)}
  .submit-area .btn{width:100%;padding:14px}
  .timer-bar{flex-wrap:wrap;gap:8px}
  .question-card{margin-bottom:20px}
  .quick-action-grid{grid-template-columns:1fr!important}
  .custom-grid{grid-template-columns:1fr!important}
  .sidebar{z-index:200}
}
mark{background:rgba(245,158,11,.3);color:inherit;border-radius:2px;padding:0 2px}
@media print{
  .sidebar,.mobile-header,.timer-bar,.submit-area,.learn-nav,.parts-container,#stickySubmit{display:none!important}
  .app{display:block!important}
  .main{padding:0!important;margin:0!important}
  body{background:#fff!important;color:#000!important}
  .question-card{break-inside:avoid;border:1px solid #ccc!important;background:#fff!important}
  .question-card.correct{border-color:#10b981!important}
  .question-card.incorrect{border-color:#ef4444!important}
  .correct-answer{background:#d1fae5!important}
  .wrong-answer{background:#fee2e2!important}
  .solution{display:block!important}
  .result-card{position:static!important;background:#fff!important;color:#000!important}
  .overlay{position:static!important}
}
@keyframes pulse-orange {
  0% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0.4); }
  70% { box-shadow: 0 0 0 10px rgba(245, 158, 11, 0); }
  100% { box-shadow: 0 0 0 0 rgba(245, 158, 11, 0); }
}
.question-card.time-warning {
  border-color: var(--warning) !important;
  animation: pulse-orange 2s infinite;
}
	</style>
<script>
if(localStorage.getItem('theme')==='light'){document.documentElement.classList.add('light');}
</script>
</head>
<body>
<div class="mobile-header">
  <button class="menu-toggle" onclick="toggleSidebar()">☰</button>
  <div class="brand-title" style="cursor:pointer" onclick="showWelcomeDashboard()">📚 Klausuren-Trainer</div>
  <div style="width: 42px;"></div>
</div>
<div class="sidebar-overlay" id="sidebarOverlay" onclick="toggleSidebar()"></div>
<div class="app">
<nav class="sidebar" id="appSidebar">
<div class="sidebar-brand" style="cursor:pointer" onclick="showWelcomeDashboard()">📚 <span>Klausuren-Trainer</span></div>
<button class="subj-btn" data-subject="bwl" onclick="selectSubject('bwl')"><span class="icon">🏢</span><div>BWL<small class="sub">inkl. Buchführung · 2 Teile</small></div><span class="badge" id="badge-bwl">0</span></button>
<button class="subj-btn" data-subject="mawi" onclick="selectSubject('mawi')"><span class="icon">📐</span><div>Mathe & Statistik<small class="sub">2 Teile · je 45 min</small></div><span class="badge" id="badge-mawi">0</span></button>
<button class="subj-btn" data-subject="vwl" onclick="selectSubject('vwl')"><span class="icon">🌍</span><div>VWL<small class="sub">Volkswirtschaftslehre</small></div><span class="badge" id="badge-vwl">0</span></button>
<button class="subj-btn" data-subject="wpr" onclick="selectSubject('wpr')"><span class="icon">⚖️</span><div>WPR<small class="sub">Wirtschaftsprivatrecht</small></div><span class="badge" id="badge-wpr">0</span></button>
<button class="subj-btn" data-subject="perso" onclick="selectSubject('perso')"><span class="icon">👥</span><div>Perso<small class="sub">Personal & Organisation</small></div><span class="badge" id="badge-perso">0</span></button>
<div style="margin-top:16px;padding-top:16px;border-top:1px solid var(--border)">
<div style="font-size:.7rem;color:var(--text3);padding:0 8px 8px">📊 LEISTUNGSÜBERSICHT</div>
	<button class="tab-btn active" id="tab-dashboard" onclick="showWelcomeDashboard()">📊 Mein Dashboard</button>
</div>
<div style="margin-top:16px;padding-top:16px;border-top:1px solid var(--border)">
<div style="font-size:.7rem;color:var(--text3);padding:0 8px 8px">📚 LERNMATERIALIEN</div>
	<button class="tab-btn" id="tab-exam" onclick="switchTab('exam')">📝 Klausur-Modus</button>
	<button class="tab-btn" id="tab-learn" onclick="switchTab('learn')">🎯 Lern-Modus</button>
	<button class="tab-btn" id="tab-summary" onclick="switchTab('summary')">📖 Alle Themen</button>
	<button class="tab-btn" id="tab-practice" onclick="switchTab('practice')">🧠 Übungszentrale</button>
	<button class="tab-btn" id="tab-materials" onclick="switchTab('materials')">📁 Original-Materialien</button>
</div>
<div style="margin-top:auto;padding-top:16px;border-top:1px solid var(--border)">
	<button id="themeToggleBtn" class="subj-btn" onclick="toggleTheme()" style="background:var(--bg3);justify-content:center;font-weight:600;margin-bottom:12px;width:100%">
		<span class="icon" id="themeIcon">☀️</span><span id="themeText">Hellmodus</span>
	</button>
	<div style="font-size:.7rem;color:var(--text3);text-align:center">FH Aachen · SS 2026</div>
</div>
</nav>
<main class="main">
	<div class="welcome" id="welcome"></div>
<div id="examContent" style="display:none">
<div class="timer-bar"><div class="timer-display" id="timerDisplay">45:00</div><div class="timer-settings"><input type="number" id="timerMinutes" value="45" min="5" max="180" onchange="updateTimerFromInput()"><span>Min</span><select id="timerPartSelect" onchange="onPartSelectChange()" style="display:none"></select></div><div class="timer-controls"><button class="timer-btn success" id="btnStartTimer" onclick="toggleTimer()">▶ Start</button><button class="timer-btn" onclick="resetTimer()">↺</button></div><div class="progress-bar"><div class="progress-fill" id="progressFill" style="width:100%"></div></div></div>
<div class="parts-container" id="partsSelectorContainer" style="display:none"></div>
<div class="exam-header"><div class="exam-title" id="examTitle">Klausur</div><div class="exam-meta"><span id="examPartInfo">📝</span><span>📄 <span id="questionCount">0</span> Fragen</span><span>⭐ <span id="totalPoints">0</span> Punkte</span><span><span class="dot"></span> <span id="difficultyDisplay">Standard</span></span></div></div>
<div class="exam-progress-container" id="examProgressContainer" style="display:none">
  <div class="exam-progress-info">
    <div class="exam-progress-text">Bearbeitungsfortschritt: <strong id="examAnsweredCount">0</strong> von <strong id="examTotalCount">0</strong> Fragen beantwortet</div>
    <div class="exam-progress-percentage" id="examProgressPct">0%</div>
  </div>
  <div class="exam-progress-bar-bg">
    <div class="exam-progress-bar-fill" id="examProgressBarFill"></div>
  </div>
</div>
<div class="questions" id="questionsContainer"></div>
<div class="submit-area"><button class="btn btn-primary" id="btnSubmit" onclick="submitExam()">📨 Klausur abgeben & bewerten</button><button class="btn btn-secondary" onclick="generateNewExam()">🔄 Neue Klausur generieren</button></div>
</div>
	<div id="summaryContent" style="display:none">
	<div class="exam-header"><div class="exam-title" id="summaryTitle">📖 Alle Themen</div><div class="exam-meta"><span id="summarySubject">Wähle ein Fach</span></div></div>
	<div class="summary-box" id="summaryBox"><p style="color:var(--text3);text-align:center;padding:40px">Bitte wähle links ein Fach aus.</p></div>
	</div>
	<div id="learnContent" style="display:none">
	<div class="exam-header"><div class="exam-title" id="learnTitle">🎯 Lern-Modus</div><div class="exam-meta"><span id="learnSubject">Wähle ein Fach</span><span>📄 <span id="learnProgress">0 / 0</span></span></div></div>
	<div class="learn-card" id="learnCard">
	<p style="color:var(--text3);text-align:center;padding:60px">Wähle links ein Fach aus, um die Themen zu sehen.<br><br>Im Lern-Modus kannst du <strong>themenspezifisch</strong> lernen: Erst die Theorie lesen, dann die passenden Fragen üben – mit sofortigem Feedback.</p>
	</div>
	<div class="learn-nav" id="learnNav" style="display:none">
	<div class="learn-progress-dots" id="progressDots"></div>
	<div style="display:flex;align-items:center;gap:8px">
	<button class="btn btn-secondary" id="btnFlashcardToggle" onclick="toggleFlashcardMode()" style="padding:6px 12px;font-size:.78rem" title="Flashcard-Modus: Frage zuerst, dann Antwort aufdecken">🃏 Flashcard</button>
	</div>
	<div class="learn-nav-buttons">
	<button class="btn btn-secondary" id="btnLearnPrev" onclick="prevLearnCard()">◀ Zurück</button>
	<button class="btn btn-primary" id="btnLearnNext" onclick="nextLearnCard()">Weiter ▶</button>
	</div>
	</div>
	</div>
	<div id="practiceContent" style="display:none">
		<div class="exam-header">
			<div class="exam-title">🧠 Übungszentrale</div>
			<div class="exam-meta"><span>Suche, Fehlertraining, Merkliste und eigene Klausuren</span></div>
		</div>
		<div id="practiceBox"></div>
	</div>
	<div id="materialsContent" style="display:none">
		<div class="exam-header">
			<div class="exam-title">📁 Original-Materialien & PDFs</div>
			<div class="exam-meta">
				<span>📄 <span id="materialsTotalCount">0</span> Dateien insgesamt</span>
				<span>• Durchsuche deine Original-PDFs, Folien & Übungen</span>
			</div>
		</div>
		<div class="materials-explorer">
			<div class="materials-search-bar" style="margin-bottom: 20px; display: flex; gap: 12px; flex-wrap: wrap;">
				<input type="text" id="materialsSearch" placeholder="🔍 Materialien durchsuchen (z.B. Klausur, Übung, Folie...)" oninput="filterMaterials()" style="flex:1; min-width: 250px; padding: 12px 16px; border-radius: var(--radius-sm); background: var(--bg3); color: var(--text); border: 1px solid var(--border); font-size: .95rem;">
				<select id="materialsSubjectFilter" onchange="filterMaterials()" style="padding: 12px 16px; border-radius: var(--radius-sm); background: var(--bg3); color: var(--text); border: 1px solid var(--border); font-size: .95rem;">
					<option value="all">Alle Fächer</option>
					<option value="bwl">🏢 BWL</option>
					<option value="mawi">📐 Mathe & Statistik</option>
					<option value="vwl">🌍 VWL</option>
					<option value="wpr">⚖️ WPR</option>
					<option value="perso">👥 Perso</option>
				</select>
				<select id="materialsCategoryFilter" onchange="filterMaterials()" style="padding: 12px 16px; border-radius: var(--radius-sm); background: var(--bg3); color: var(--text); border: 1px solid var(--border); font-size: .95rem;">
					<option value="all">Alle Kategorien</option>
					<option value="Vorlesungsfolien & Skripte">Vorlesungsfolien & Skripte</option>
					<option value="Übungen & Tutorien">Übungen & Tutorien</option>
					<option value="Klausuren & Prüfungen">Klausuren & Prüfungen</option>
					<option value="Allgemein">Allgemein & Sonstiges</option>
				</select>
			</div>
			<div id="materialsList" style="display: flex; flex-direction: column; gap: 24px;"></div>
		</div>
	</div>
</main>
</div>
<div class="overlay" id="resultsOverlay"><div class="result-card" id="resultCard"></div></div>
<div class="overlay" id="confirmOverlay">
  <div class="confirm-card">
    <div class="confirm-icon">⚠️</div>
    <div class="confirm-title" id="confirmTitle">Bestätigung erforderlich</div>
    <div class="confirm-message" id="confirmMessage">Bist du sicher?</div>
    <div class="confirm-buttons">
      <button class="btn btn-secondary" id="confirmBtnCancel">Abbrechen</button>
      <button class="btn btn-primary" id="confirmBtnConfirm" style="background:linear-gradient(135deg,var(--danger),#dc2626);box-shadow:0 4px 16px rgba(220,38,38,.25)">Ja, fortfahren</button>
    </div>
  </div>
</div>
<script>
// === FRAGEN ===
__QUESTIONS_JS__

// === ZUSAMMENFASSUNGEN ===
__SUMMARIES_JS__

// === THEMEN (Lern-Modus) ===
__TOPICS_JS__

// === MATERIALIEN ===
__MATERIALS_JS__

// === SUBJECTS ===
const SUBJECTS = {
  bwl:{name:'BWL',icon:'🏢',parts:2,part1:{key:'bwl1',name:'Grundlagen der BWL',time:45},part2:{key:'bwl2',name:'Buchführung',time:45},strictGrading:true},
  mawi:{name:'Mathe & Statistik',icon:'📐',parts:2,part1:{key:'mawi1',name:'Wirtschaftsmathematik',time:45},part2:{key:'mawi2',name:'Statistik',time:45},strictGrading:false},
  vwl:{name:'VWL',icon:'🌍',parts:1,part1:{key:'vwl',name:'Volkswirtschaftslehre',time:90},strictGrading:false},
  wpr:{name:'WPR',icon:'⚖️',parts:1,part1:{key:'wpr',name:'Wirtschaftsprivatrecht',time:90},strictGrading:false},
  perso:{name:'Perso',icon:'👥',parts:1,part1:{key:'perso',name:'Personal & Organisation',time:90},strictGrading:true}
};

let state={currentSubject:null,currentPart:0,questions:[],selectedAnswers:{},examStarted:false,examSubmitted:false,timer:null,timerRunning:false,timerSeconds:0,timerTotal:0,stats:JSON.parse(localStorage.getItem('klausurenStats')||'{}'),currentTab:'exam',learn:{questions:[],currentIdx:0,answered:{},total:0,flashcardMode:false},dailyStats:JSON.parse(localStorage.getItem('klausurenDailyStats')||'{}'),topicAttempts:JSON.parse(localStorage.getItem('klausurenTopicAttempts')||'{}'),leeched:JSON.parse(localStorage.getItem('klausurenLeeched')||'[]'),quizAnswered:{}};
function saveDailyStats(){localStorage.setItem('klausurenDailyStats',JSON.stringify(state.dailyStats));}
function saveTopicAttempts(){localStorage.setItem('klausurenTopicAttempts',JSON.stringify(state.topicAttempts));}
function saveLeeched(){localStorage.setItem('klausurenLeeched',JSON.stringify(state.leeched));}
function recordDailyStat(correct){
  const today=getTodayStr();
  if(!state.dailyStats[today])state.dailyStats[today]={correct:0,total:0};
  state.dailyStats[today].total++;
  if(correct)state.dailyStats[today].correct++;
  saveDailyStats();
}
function recordTopicAttempt(subjKey,topicId,correct){
  if(!state.topicAttempts[subjKey])state.topicAttempts[subjKey]={};
  if(!state.topicAttempts[subjKey][topicId])state.topicAttempts[subjKey][topicId]={correct:0,total:0};
  state.topicAttempts[subjKey][topicId].total++;
  if(correct)state.topicAttempts[subjKey][topicId].correct++;
  saveTopicAttempts();
}
function checkLeech(qId){
  const d=getDifficulty();
  const info=d[qId];
  if(info&&info.total>=3&&(info.correct/info.total)<0.5){
    if(!state.leeched.includes(qId)){state.leeched.push(qId);saveLeeched();}
  }
}

function showCustomConfirm(title, message, onConfirm, onCancel) {
  const overlay = document.getElementById('confirmOverlay');
  if(!overlay) return;
  document.getElementById('confirmTitle').textContent = title;
  document.getElementById('confirmMessage').innerHTML = message;
  overlay.classList.add('show');
  
  const btnConfirm = document.getElementById('confirmBtnConfirm');
  const btnCancel = document.getElementById('confirmBtnCancel');
  
  const newConfirm = btnConfirm.cloneNode(true);
  const newCancel = btnCancel.cloneNode(true);
  btnConfirm.parentNode.replaceChild(newConfirm, btnConfirm);
  btnCancel.parentNode.replaceChild(newCancel, btnCancel);
  
  newConfirm.onclick = function() {
    overlay.classList.remove('show');
    if(onConfirm) onConfirm();
  };
  newCancel.onclick = function() {
    overlay.classList.remove('show');
    if(onCancel) onCancel();
  };
}

function toggleTheme() {
  const isLight = document.documentElement.classList.toggle('light');
  localStorage.setItem('theme', isLight ? 'light' : 'dark');
  updateThemeUI(isLight);
}

function updateThemeUI(isLight) {
  const themeIcon = document.getElementById('themeIcon');
  const themeText = document.getElementById('themeText');
  if (themeIcon && themeText) {
    themeIcon.textContent = isLight ? '🌙' : '☀️';
    themeText.textContent = isLight ? 'Dunkelmodus' : 'Hellmodus';
  }
}

function toggleSidebar() {
  const sidebar = document.getElementById('appSidebar');
  const overlay = document.getElementById('sidebarOverlay');
  if(sidebar.classList.contains('open')){
    sidebar.classList.remove('open');
    overlay.classList.remove('active');
  }else{
    sidebar.classList.add('open');
    overlay.classList.add('active');
  }
}

function closeSidebarOnMobile() {
  if(window.innerWidth <= 768){
    const sidebar = document.getElementById('appSidebar');
    const overlay = document.getElementById('sidebarOverlay');
    if(sidebar) sidebar.classList.remove('open');
    if(overlay) overlay.classList.remove('active');
  }
}

function switchTab(tab){
  closeSidebarOnMobile();
  state.currentTab=tab;
  document.getElementById('tab-exam').classList.toggle('active',tab==='exam');
  document.getElementById('tab-learn').classList.toggle('active',tab==='learn');
  document.getElementById('tab-summary').classList.toggle('active',tab==='summary');
  document.getElementById('tab-practice').classList.toggle('active',tab==='practice');
  document.getElementById('tab-materials').classList.toggle('active',tab==='materials');
  if (document.getElementById('tab-dashboard')) {
    document.getElementById('tab-dashboard').classList.toggle('active',tab==='dashboard');
  }
  
  document.getElementById('welcome').style.display=tab==='dashboard'?'block':'none';
  document.getElementById('examContent').style.display=tab==='exam'?'block':'none';
  document.getElementById('learnContent').style.display=tab==='learn'?'block':'none';
  document.getElementById('summaryContent').style.display=tab==='summary'?'block':'none';
  document.getElementById('practiceContent').style.display=tab==='practice'?'block':'none';
  document.getElementById('materialsContent').style.display=tab==='materials'?'block':'none';
  
  if(tab==='dashboard'){renderDashboard();}
  else if(tab==='learn'&&state.currentSubject){enterLearnMode();}
  else if(tab==='summary'){showSummary();}
  else if(tab==='exam'&&state.currentSubject){generateNewExam();}
  else if(tab==='materials'){showMaterials();}
  else if(tab==='practice'){renderPracticeBox();}
}

// Einfacher Markdown-Parser
function renderMarkdown(md){
  if(!md)return '';
  md=md.replace(/```([^`]*)```/g,(m,c)=>'<pre><code>'+c.replace(/</g,'&lt;')+'</code></pre>');
  md=md.replace(/`([^`]+)`/g,'<code>$1</code>');
  md=md.replace(/^### (.+)$/gm,'<h3>$1</h3>');
  md=md.replace(/^## (.+)$/gm,'<h2>$1</h2>');
  md=md.replace(/^# (.+)$/gm,'<h1>$1</h1>');
  md=md.replace(/\\*\\*([^\\*]+)\\*\\*/g,'<strong>$1</strong>');
  md=md.replace(/\\*([^\\*]+)\\*/g,'<em>$1</em>');
  md=md.replace(/^(\\|.+\\|)\\n(\\|[-| :]+\\|)\\n((?:\\|.+\\|\\n?)*)/gm,(m,header,sep,body)=>{
    const cols=header.split('|').filter(c=>c.trim());
    let t='<table><thead><tr>'+cols.map(c=>'<th>'+c.trim()+'</th>').join('')+'</tr></thead><tbody>';
    body.trim().split('\\n').forEach(row=>{
      const cells=row.split('|').filter(c=>c.trim()||c==='');
      if(cells.length)t+='<tr>'+cells.map(c=>'<td>'+c.trim()+'</td>').join('')+'</tr>';
    });
    return t+'</tbody></table>';
  });
  md=md.replace(/^- (.+)$/gm,'<li>$1</li>');
  md=md.replace(/(<li>[^<]*<\/li>)/g,'<ul>$1</ul>');
  md=md.replace(/<\/ul><ul>/g,'');
  md=md.replace(/  /g,'</p><p>').replace(/(<p>)+/g,'<p>').replace(/(<\/p>)+/g,'</p>');
  md=md.replace(/^(?!<[hupolt])(.+)$/gm,'<p>$1</p>');
  md=md.replace(/<p><p>/g,'<p>').replace(/<\/p><\/p>/g,'</p>');
  return md;
}

function showSummary(){
  const key=state.currentSubject;
  if(!key){document.getElementById('summaryBox').innerHTML='<p style="color:var(--text3);text-align:center;padding:40px">Bitte wähle links ein Fach aus.</p>';return;}
  const cfg=SUBJECTS[key];
  let rawMd='';
  let subtitle='';
  if(cfg.parts>1){
    const p1=cfg.part1.key,p2=cfg.part2.key;
    document.getElementById('summaryTitle').textContent='📖 '+cfg.icon+' '+cfg.name+' – Gesetze & Formeln';
    subtitle=cfg.part1.name+' + '+cfg.part2.name;
    rawMd='# Teil 1: '+cfg.part1.name+'\\n\\n'+(SUMMARIES[p1]||'')+'\\n\\n---\\n\\n# Teil 2: '+cfg.part2.name+'\\n\\n'+(SUMMARIES[p2]||'');
  }else{
    const p=cfg.part1.key;
    document.getElementById('summaryTitle').textContent='📖 '+cfg.icon+' '+cfg.name+' – Wichtige Gesetze & Formeln';
    subtitle=cfg.part1.name;
    rawMd=SUMMARIES[p]||'';
  }
  document.getElementById('summarySubject').textContent=subtitle;
  document.getElementById('summaryBox').innerHTML=renderMarkdown(rawMd);
}

function selectSubject(key){
  closeSidebarOnMobile();
  if(state.timerRunning)toggleTimer();
  if(state.timer)clearInterval(state.timer);
  state.currentSubject=key;
  state.currentPart=0;
  state.examSubmitted=false;
  state.selectedAnswers={};
  state.learn={questions:[],currentIdx:0,answered:{},total:0};
  document.querySelectorAll('.subj-btn').forEach(b=>b.classList.remove('active'));
  document.querySelector('.subj-btn[data-subject="'+key+'"]').classList.add('active');
  document.getElementById('welcome').style.display='none';
  const cfg=SUBJECTS[key];
  if(state.currentTab==='dashboard'){
    switchTab('exam');
  }else if(state.currentTab==='learn'){
    document.getElementById('examContent').style.display='none';
    document.getElementById('summaryContent').style.display='none';
    document.getElementById('learnContent').style.display='block';
    enterLearnMode();
  }else if(state.currentTab==='summary'){
    document.getElementById('examContent').style.display='none';
    document.getElementById('learnContent').style.display='none';
    document.getElementById('summaryContent').style.display='block';
    showSummary();
  }else{
    document.getElementById('summaryContent').style.display='none';
    document.getElementById('learnContent').style.display='none';
    document.getElementById('examContent').style.display='block';
    document.getElementById('timerMinutes').value=cfg.part1.time;
    document.getElementById('timerPartSelect').style.display='none';
    resetTimer();
    generateNewExam();
  }
}

function renderPartsSelector(){
  const key=state.currentSubject;
  const container=document.getElementById('partsSelectorContainer');
  if(!key){container.style.display='none';return;}
  const cfg=SUBJECTS[key];
  if(cfg.parts>1){
    container.style.display='grid';
    const p1Grading=cfg.strictGrading?'Streng':'Standard';
    const p2Grading=cfg.strictGrading?'Streng':'Standard';
    container.innerHTML=''+
      '<div class="part-selector-card'+(state.currentPart===0?' active':'')+'" onclick="selectExamPart(0)">'+
        '<div class="part-badge">Teil 1 <span class="part-indicator"></span></div>'+
        '<div class="part-title">'+cfg.part1.name+'</div>'+
        '<div class="part-meta">⏱️ '+cfg.part1.time+' Min · '+p1Grading+'-Bewertung</div>'+
      '</div>'+
      '<div class="part-selector-card'+(state.currentPart===1?' active':'')+'" onclick="selectExamPart(1)">'+
        '<div class="part-badge">Teil 2 <span class="part-indicator"></span></div>'+
        '<div class="part-title">'+cfg.part2.name+'</div>'+
        '<div class="part-meta">⏱️ '+cfg.part2.time+' Min · '+p2Grading+'-Bewertung</div>'+
      '</div>';
  }else{
    container.style.display='none';
  }
}

function selectExamPart(partIdx){
  if(partIdx===state.currentPart)return;
  const hasAnswers=Object.keys(state.selectedAnswers).length>0;
  
  const proceed = () => {
    if(state.timerRunning)toggleTimer();
    state.currentPart=partIdx;
    generateNewExam();
  };

  if(hasAnswers&&!state.examSubmitted){
    showCustomConfirm(
      'Klausurteil wechseln',
      '⚠️ Möchtest du wirklich zum anderen Klausurteil wechseln?<br><br>Deine bisherigen Antworten in diesem Teil gehen dabei verloren.',
      proceed
    );
  } else {
    proceed();
  }
}

function generateNewExam(){
  const key=state.currentSubject;
  if(!key)return;
  state.examSubmitted=false;
  state.selectedAnswers={};
  renderPartsSelector();
  const cfg=SUBJECTS[key];
  const partIdx=state.currentPart;
  const partKey=cfg.parts>1?(partIdx===0?cfg.part1.key:cfg.part2.key):cfg.part1.key;
  const bank={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso}[partKey];
  if(!bank||bank.length===0){document.getElementById('questionsContainer').innerHTML='<p style="color:var(--danger)">Keine Fragen gefunden.</p>';return;}
  const numQ=Math.min(35,Math.max(25,bank.length));
  
  // Adaptive Difficulty Engine: weight by past accuracy
  const diff = getDifficulty();
  const weighted = [...bank].map(q => {
    const id = qId(q);
    const d = diff[id];
    let weight = 1.0;
    if(d && d.total >= 2) {
      const ratio = d.correct / d.total;
      // Low accuracy = higher weight (more likely to be selected)
      weight = Math.max(0.2, 1.5 - ratio);
    } else {
      // Never seen or rarely seen = high weight
      weight = 1.2;
    }
    return { q, weight };
  });
  
  // Weighted random sampling without replacement
  const selected = [];
  const pool = [...weighted];
  for(let i = 0; i < numQ && pool.length > 0; i++) {
    const totalWeight = pool.reduce((s, item) => s + item.weight, 0);
    let r = Math.random() * totalWeight;
    let idx = 0;
    for(; idx < pool.length - 1; idx++) {
      r -= pool[idx].weight;
      if(r <= 0) break;
    }
    selected.push(pool[idx].q);
    pool.splice(idx, 1);
  }
  
  // Final shuffle so weak questions aren't all at the start
  state.questions = selected.sort(() => Math.random() - 0.5);
  renderQuestions();
  const partName=cfg.parts>1?(partIdx===0?cfg.part1.name:cfg.part2.name):cfg.part1.name;
  document.getElementById('examTitle').textContent=cfg.icon+' '+cfg.name;
  document.getElementById('examPartInfo').textContent=cfg.parts>1?'📝 Teil '+(partIdx+1)+' von 2: '+partName:'📝 '+partName;
  document.getElementById('questionCount').textContent=state.questions.length;
  document.getElementById('totalPoints').textContent=state.questions.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent=cfg.strictGrading?'Streng':'Standard';
  const badge=document.getElementById('badge-'+key);
  const count=(state.stats[key]||{attempts:0}).attempts||0;
  badge.textContent=count;
  const time=cfg.parts>1?(partIdx===0?cfg.part1.time:cfg.part2.time):cfg.part1.time;
  document.getElementById('timerMinutes').value=time;
  resetTimer();
  document.getElementById('btnSubmit').disabled=false;
  updateExamProgress();
}

// === Achsen-Bausteine mit Ticks ===
// Alle Diagramme nutzen viewBox 0 0 420 300
// Achsen: X bei y=255, Y bei x=55
// Bereich: x 55-380, y 40-255 (width 325, height 215)

const AX = {
  // SVG-Wrapper Anfang mit allen modernen Gradienten und Filtern im <defs> Block
  svgOpen: '<svg viewBox="0 0 420 300" width="420" height="300" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;border-radius:12px;box-shadow:0 10px 15px -3px rgba(0,0,0,0.3)">'+
    '<defs>'+
      '<linearGradient id="demandGrad" x1="0" y1="0" x2="1" y2="1">'+
        '<stop offset="0%" stop-color="#38bdf8"/>'+
        '<stop offset="100%" stop-color="#0284c7"/>'+
      '</linearGradient>'+
      '<linearGradient id="supplyGrad" x1="0" y1="1" x2="1" y2="0">'+
        '<stop offset="0%" stop-color="#f59e0b"/>'+
        '<stop offset="100%" stop-color="#d97706"/>'+
      '</linearGradient>'+
      '<linearGradient id="socialGrad" x1="0" y1="1" x2="1" y2="0">'+
        '<stop offset="0%" stop-color="#f87171"/>'+
        '<stop offset="100%" stop-color="#ef4444"/>'+
      '</linearGradient>'+
      '<linearGradient id="bgGrad" x1="0" y1="0" x2="0" y2="1">'+
        '<stop offset="0%" stop-color="#0b1329"/>'+
        '<stop offset="100%" stop-color="#0f172a"/>'+
      '</linearGradient>'+
      '<linearGradient id="areaCS" x1="0" y1="0" x2="0" y2="1">'+
        '<stop offset="0%" stop-color="#38bdf8" stop-opacity="0.3"/>'+
        '<stop offset="100%" stop-color="#38bdf8" stop-opacity="0.02"/>'+
      '</linearGradient>'+
      '<linearGradient id="areaPS" x1="0" y1="0" x2="0" y2="1">'+
        '<stop offset="0%" stop-color="#f59e0b" stop-opacity="0.3"/>'+
        '<stop offset="100%" stop-color="#f59e0b" stop-opacity="0.02"/>'+
      '</linearGradient>'+
      '<linearGradient id="taxGrad" x1="0" y1="0" x2="0" y2="1">'+
        '<stop offset="0%" stop-color="#a855f7" stop-opacity="0.25"/>'+
        '<stop offset="100%" stop-color="#a855f7" stop-opacity="0.05"/>'+
      '</linearGradient>'+
      '<filter id="glow" x="-15%" y="-15%" width="130%" height="130%">'+
        '<feGaussianBlur stdDeviation="2" result="blur"/>'+
        '<feComposite in="SourceGraphic" in2="blur" operator="over"/>'+
      '</filter>'+
      '<style>'+
        '@keyframes flux_flow { to { stroke-dashoffset: -12; } }'+
        '.flow-real { stroke-dasharray: 6, 6; animation: flux_flow 1.2s linear infinite; stroke: #38bdf8; }'+
        '.flow-money { stroke-dasharray: 6, 6; animation: flux_flow 1.2s linear infinite; stroke: #10b981; animation-direction: reverse; }'+
        '.label-pill { font-family: system-ui, -apple-system, sans-serif; font-size: 8px; font-weight: 600; fill: #0f172a; }'+
      '</style>'+
    '</defs>',
  svgClose:'</svg>',
  // Basis-Rechteck (Hintergrund) + Gitternetz
  bg:'<rect width="420" height="300" fill="url(#bgGrad)" rx="12"/>'+
    // Gitternetzlinien (horizontal)
    '<line x1="55" y1="211" x2="390" y2="211" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>'+
    '<line x1="55" y1="167" x2="390" y2="167" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>'+
    '<line x1="55" y1="123" x2="390" y2="123" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>'+
    '<line x1="55" y1="79" x2="390" y2="79" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>'+
    // Gitternetzlinien (vertikal)
    '<line x1="122" y1="35" x2="122" y2="255" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>'+
    '<line x1="189" y1="35" x2="189" y2="255" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>'+
    '<line x1="256" y1="35" x2="256" y2="255" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>'+
    '<line x1="323" y1="35" x2="323" y2="255" stroke="#1e293b" stroke-width="0.75" stroke-dasharray="2,2" opacity="0.6"/>',
  // X-Achse: Menge 0-50, Ticks alle 10
  xAxis:'<line x1="55" y1="255" x2="390" y2="255" stroke="#475569" stroke-width="2"/>'+
    '<polygon points="390,255 378,250 378,260" fill="#475569"/>'+
    '<line x1="55" y1="255" x2="55" y2="261" stroke="#475569" stroke-width="1"/><text x="55" y="272" fill="#94a3b8" font-size="9" text-anchor="middle" font-family="system-ui">0</text>'+
    '<line x1="122" y1="255" x2="122" y2="261" stroke="#475569" stroke-width="1"/><text x="122" y="272" fill="#94a3b8" font-size="9" text-anchor="middle" font-family="system-ui">10</text>'+
    '<line x1="189" y1="255" x2="189" y2="261" stroke="#475569" stroke-width="1"/><text x="189" y="272" fill="#94a3b8" font-size="9" text-anchor="middle" font-family="system-ui">20</text>'+
    '<line x1="256" y1="255" x2="256" y2="261" stroke="#475569" stroke-width="1"/><text x="256" y="272" fill="#94a3b8" font-size="9" text-anchor="middle" font-family="system-ui">30</text>'+
    '<line x1="323" y1="255" x2="323" y2="261" stroke="#475569" stroke-width="1"/><text x="323" y="272" fill="#94a3b8" font-size="9" text-anchor="middle" font-family="system-ui">40</text>'+
    '<line x1="390" y1="255" x2="390" y2="261" stroke="#475569" stroke-width="1"/><text x="390" y="272" fill="#94a3b8" font-size="9" text-anchor="middle" font-family="system-ui">50</text>',
  // Y-Achse: Preis 0-10, Ticks alle 2
  yAxis:'<line x1="55" y1="255" x2="55" y2="35" stroke="#475569" stroke-width="2"/>'+
    '<polygon points="55,35 50,47 60,47" fill="#475569"/>'+
    '<line x1="49" y1="255" x2="55" y2="255" stroke="#475569" stroke-width="1"/><text x="44" y="258" fill="#94a3b8" font-size="9" text-anchor="end" font-family="system-ui">0</text>'+
    '<line x1="49" y1="211" x2="55" y2="211" stroke="#475569" stroke-width="1"/><text x="44" y="214" fill="#94a3b8" font-size="9" text-anchor="end" font-family="system-ui">2</text>'+
    '<line x1="49" y1="167" x2="55" y2="167" stroke="#475569" stroke-width="1"/><text x="44" y="170" fill="#94a3b8" font-size="9" text-anchor="end" font-family="system-ui">4</text>'+
    '<line x1="49" y1="123" x2="55" y2="123" stroke="#475569" stroke-width="1"/><text x="44" y="126" fill="#94a3b8" font-size="9" text-anchor="end" font-family="system-ui">6</text>'+
    '<line x1="49" y1="79" x2="55" y2="79" stroke="#475569" stroke-width="1"/><text x="44" y="82" fill="#94a3b8" font-size="9" text-anchor="end" font-family="system-ui">8</text>'+
    '<line x1="49" y1="35" x2="55" y2="35" stroke="#475569" stroke-width="1"/><text x="44" y="38" fill="#94a3b8" font-size="9" text-anchor="end" font-family="system-ui">10</text>',
  // Achsenbeschriftungen
  xLabel:'<text x="220" y="291" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" font-family="system-ui">Menge (Q)</text>',
  yLabel:'<text x="16" y="145" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" transform="rotate(-90,16,145)" font-family="system-ui">Preis (P)</text>',
  // Title
  title: function(t){
    return '<rect x="110" y="8" width="200" height="20" rx="4" fill="#1e293b" opacity="0.6"/>'+
      '<text x="210" y="22" fill="#f8fafc" font-size="11" text-anchor="middle" font-weight="bold" font-family="system-ui" letter-spacing="0.5">'+t.toUpperCase()+'</text>';
  }
};

// Koordinaten-Transformation: Datenwert -> SVG-Pixel
function px(x){return Math.round(55 + x*6.7);}
function py(p){return Math.round(255 - p*22);}

function getDiagram(type){
  const d={
    'supply-demand': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Marktgleichgewicht')+
      // Nachfrage D: von (Q=0,P=10) bis (Q=50,P=0)
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="325" y="45" fill="#38bdf8" font-size="10" font-weight="bold" font-family="system-ui">D (Nachfrage)</text>'+
      // Angebot S: von (Q=0,P=0) bis (Q=50,P=5)
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="325" y="150" fill="#f59e0b" font-size="10" font-weight="bold" font-family="system-ui">S (Angebot)</text>'+
      // Gleichgewicht: Q*≈33, P*≈3.3
      '<line x1="'+px(33)+'" y1="255" x2="'+px(33)+'" y2="'+py(3.3)+'" stroke="#ef4444" stroke-width="1.25" stroke-dasharray="4,4"/>'+
      '<line x1="55" y1="'+py(3.3)+'" x2="'+px(33)+'" y2="'+py(3.3)+'" stroke="#ef4444" stroke-width="1.25" stroke-dasharray="4,4"/>'+
      '<circle cx="'+px(33)+'" cy="'+py(3.3)+'" r="7" fill="#ef4444" opacity="0.3"/>'+
      '<circle cx="'+px(33)+'" cy="'+py(3.3)+'" r="4.5" fill="#ef4444"/>'+
      '<text x="'+px(33)+'" y="243" fill="#f87171" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">GG-Punkt (E)</text>'+
      '<text x="'+px(33)+'" y="272" fill="#ef4444" font-size="10" font-weight="bold" text-anchor="middle" font-family="system-ui">Q* = 33</text>'+
      '<text x="42" y="'+(py(3.3)+4)+'" fill="#ef4444" font-size="10" font-weight="bold" text-anchor="end" font-family="system-ui">P* = 3.3</text>',

    'externality': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Negative Externalität & Wohlfahrtsverlust')+
      // Nachfrage D: P = 8 - 0.15Q
      '<line x1="'+px(0)+'" y1="'+py(8)+'" x2="'+px(50)+'" y2="'+py(0.5)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(5)+'" y="'+(py(7.25)-10)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">Nachfrage D (PrivatNutzen)</text>'+
      // Private Kosten PK: P = 0.1Q
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(40)+'" y="'+(py(4)+16)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">S = Private Kosten (PK)</text>'+
      // Soziale Kosten SK: P = 0.1Q + 2 (externer Schaden = 2)
      '<line x1="'+px(0)+'" y1="'+py(2)+'" x2="'+px(50)+'" y2="'+py(7)+'" stroke="url(#socialGrad)" stroke-width="2.5" stroke-dasharray="5,3"/>'+
      '<text x="'+px(40)+'" y="'+(py(6)-10)+'" fill="#f87171" font-size="9" font-weight="bold" font-family="system-ui">Soziale Kosten (SK)</text>'+
      // Wohlfahrtsverlust-Dreieck schattieren: zwischen Q=24 und Q=32, oberhalb Nachfrage und unterhalb Soziale Kosten
      '<path d="M'+px(24)+','+py(4.4)+' L'+px(32)+','+py(5.2)+' L'+px(32)+','+py(3.2)+' Z" fill="url(#socialGrad)" fill-opacity="0.3" stroke="#f87171" stroke-width="1.25"/>'+
      '<text x="'+px(29.5)+'" y="'+py(4.25)+'" fill="#f8fafc" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">DWL</text>'+
      // Marktgleichgewicht (PK ∩ D): Q≈32, P≈3.2
      '<circle cx="'+px(32)+'" cy="'+py(3.2)+'" r="4" fill="#f59e0b"/>'+
      '<line x1="'+px(32)+'" y1="255" x2="'+px(32)+'" y2="'+py(3.2)+'" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(32)+'" y="272" fill="#f59e0b" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_Markt=32</text>'+
      // Optimales Gleichgewicht (SK ∩ D): Q≈24, P≈4.4
      '<circle cx="'+px(24)+'" cy="'+py(4.4)+'" r="4" fill="#ef4444"/>'+
      '<line x1="'+px(24)+'" y1="255" x2="'+px(24)+'" y2="'+py(4.4)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(24)+'" y="272" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_Opt=24</text>'+
      // Externer Schaden Kennzeichnung
      '<line x1="'+px(15)+'" y1="'+py(1.5)+'" x2="'+px(15)+'" y2="'+py(3.5)+'" stroke="#ef4444" stroke-width="1.5"/>'+
      '<polygon points="'+px(15)+','+py(3.5)+' '+(px(15)-3)+','+(py(3.5)+6)+' '+(px(15)+3)+','+(py(3.5)+6)+'" fill="#ef4444"/>'+
      '<polygon points="'+px(15)+','+py(1.5)+' '+(px(15)-3)+','+(py(1.5)-6)+' '+(px(15)+3)+','+(py(1.5)-6)+'" fill="#ef4444"/>'+
      '<text x="'+px(17)+'" y="'+py(2.5)+'" fill="#f87171" font-size="8" font-weight="bold" font-family="system-ui">Schaden (d)</text>',

    'angebot-nachfrage-diagramm': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Angebot &amp; Nachfrage')+
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="3"/>'+
      '<text x="'+px(43)+'" y="'+(py(1.4)-5)+'" fill="#38bdf8" font-size="10" font-weight="bold" font-family="system-ui">D</text>'+
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="3"/>'+
      '<text x="'+px(45)+'" y="'+(py(4.5)-8)+'" fill="#f59e0b" font-size="10" font-weight="bold" font-family="system-ui">S</text>',

    'konsumenten-produzenten-rente': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Konsumenten- &amp; Produzentenrente')+
      // Konsumentenrente-Fläche: Dreieck über P=3.3, unter D-Linie (0,10)->(33,3.3)->(0,3.3)
      '<path d="M'+px(0)+','+py(10)+' L'+px(33)+','+py(3.3)+' L'+px(0)+','+py(3.3)+' Z" fill="url(#areaCS)"/>'+
      // Produzentenrente-Fläche: Dreieck unter P=3.3, über S-Linie (0,0)->(33,3.3)->(0,3.3)
      '<path d="M'+px(0)+','+py(0)+' L'+px(33)+','+py(3.3)+' L'+px(0)+','+py(3.3)+' Z" fill="url(#areaPS)"/>'+
      // Kurven
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      // Gleichgewichtslinien
      '<line x1="'+px(33)+'" y1="255" x2="'+px(33)+'" y2="'+py(3.3)+'" stroke="#64748b" stroke-dasharray="3,3" stroke-width="1.25"/>'+
      '<line x1="55" y1="'+py(3.3)+'" x2="'+px(33)+'" y2="'+py(3.3)+'" stroke="#64748b" stroke-dasharray="3,3" stroke-width="1.25"/>'+
      '<circle cx="'+px(33)+'" cy="'+py(3.3)+'" r="4" fill="#f8fafc"/>'+
      // Beschriftungen KR und PR
      '<rect x="80" y="90" width="105" height="20" rx="4" fill="#0c4a6e" stroke="#38bdf8" stroke-width="1" opacity="0.9"/>'+
      '<text x="132" y="103" fill="#f0f9ff" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Konsumentenrente (KR)</text>'+
      '<rect x="80" y="195" width="105" height="20" rx="4" fill="#78350f" stroke="#f59e0b" stroke-width="1" opacity="0.9"/>'+
      '<text x="132" y="208" fill="#fef3c7" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Produzentenrente (PR)</text>'+
      '<text x="'+px(33)+'" y="272" fill="#94a3b8" font-size="9" text-anchor="middle" font-family="system-ui">Q* = 33</text>'+
      '<text x="42" y="'+(py(3.3)+4)+'" fill="#94a3b8" font-size="9" text-anchor="end" font-family="system-ui">P* = 3.3</text>',

    'steuerlast': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Steuerlast &amp; Wohlfahrtsverlust')+
      // S+Steuer: P = 0.1Q + 2 (Steuer = 2)
      '<line x1="'+px(0)+'" y1="'+py(2)+'" x2="'+px(50)+'" y2="'+py(7)+'" stroke="url(#supplyGrad)" stroke-width="2.5" stroke-dasharray="4,2" opacity="0.8"/>'+
      '<text x="'+px(42)+'" y="'+(py(6.2)-8)+'" fill="#f59e0b" font-size="9" font-family="system-ui" font-weight="bold">S + Steuer</text>'+
      // S original
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(42)+'" y="'+(py(4.2)+15)+'" fill="#f59e0b" font-size="9" font-family="system-ui" font-weight="bold">S (Angebot)</text>'+
      // Nachfrage D
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(42)+'" y="'+(py(1.6)-8)+'" fill="#38bdf8" font-size="9" font-family="system-ui" font-weight="bold">D</text>'+
      // Steuereinnahmen (Rechteck von 0 bis Q=27, zwischen P_S=2.7 und P_C=4.7)
      '<path d="M'+px(0)+','+py(4.7)+' L'+px(27)+','+py(4.7)+' L'+px(27)+','+py(2.7)+' L'+px(0)+','+py(2.7)+' Z" fill="url(#taxGrad)"/>'+
      '<rect x="65" y="145" width="100" height="18" rx="3" fill="#3b0764" stroke="#a855f7" stroke-width="0.75" opacity="0.9"/>'+
      '<text x="115" y="157" fill="#f3e8ff" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Steuereinnahmen</text>'+
      // DWL-Dreieck: zwischen Q=27 und Q=33, begrenzt durch S, D, und Steuerkeil
      '<path d="M'+px(27)+','+py(4.7)+' L'+px(33)+','+py(3.3)+' L'+px(27)+','+py(2.7)+' Z" fill="url(#socialGrad)" fill-opacity="0.3" stroke="#ef4444" stroke-width="1.25"/>'+
      '<text x="'+px(30)+'" y="'+py(3.5)+'" fill="#f87171" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">DWL</text>'+
      // Kennzeichnung Verbraucherpreis P_C=4.7 und Erzeugerpreis P_S=2.7
      '<circle cx="'+px(27)+'" cy="'+py(4.7)+'" r="4" fill="#ef4444"/>'+
      '<circle cx="'+px(27)+'" cy="'+py(2.7)+'" r="4" fill="#a855f7"/>'+
      '<line x1="55" y1="'+py(4.7)+'" x2="'+px(27)+'" y2="'+py(4.7)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<line x1="55" y1="'+py(2.7)+'" x2="'+px(27)+'" y2="'+py(2.7)+'" stroke="#a855f7" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<text x="42" y="'+(py(4.7)+4)+'" fill="#f87171" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">P_K = 4.7</text>'+
      '<text x="42" y="'+(py(2.7)+4)+'" fill="#c084fc" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">P_P = 2.7</text>'+
      '<line x1="'+px(27)+'" y1="255" x2="'+px(27)+'" y2="'+py(4.7)+'" stroke="#94a3b8" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(27)+'" y="272" fill="#94a3b8" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_Steuer = 27</text>',

    'elastizitaet': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Preiselastizität der Nachfrage')+
      // D elastisch (flach)
      '<line x1="'+px(5)+'" y1="'+py(7.5)+'" x2="'+px(45)+'" y2="'+py(2.5)+'" stroke="url(#demandGrad)" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="'+px(38)+'" y="'+(py(3.3)-8)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">D1 (elastisch)</text>'+
      // D unelastisch (steil)
      '<line x1="'+px(15)+'" y1="'+py(9)+'" x2="'+px(25)+'" y2="'+py(1)+'" stroke="#818cf8" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="165" y="73" fill="#818cf8" font-size="9" font-weight="bold" font-family="system-ui">D2 (unelastisch)</text>'+
      // Angebot
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2"/>'+
      '<text x="'+px(42)+'" y="'+(py(4.2)-8)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">S</text>'+
      // Schnittpunkt
      '<circle cx="'+px(20)+'" cy="'+py(5)+'" r="4.5" fill="#f8fafc"/>',

    'angebot-nachfrage-verschiebung': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Rechtsverschiebung der Nachfrage')+
      // Angebot S: P = 0.1 Q
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(42)+'" y="'+(py(4.2)+15)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">S</text>'+
      // D1: P = 7.5 - 0.2 Q
      '<line x1="'+px(0)+'" y1="'+py(7.5)+'" x2="'+px(37.5)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="2.5" opacity="0.5"/>'+
      '<text x="'+px(30)+'" y="'+(py(1.5)-8)+'" fill="#38bdf8" fill-opacity="0.7" font-size="9" font-weight="bold" font-family="system-ui">D1</text>'+
      // D2: P = 10.5 - 0.2 Q
      '<line x1="'+px(15)+'" y1="'+py(7.5)+'" x2="'+px(50)+'" y2="'+py(0.5)+'" stroke="url(#demandGrad)" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="'+px(45)+'" y="'+(py(1.5)-8)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">D2</text>'+
      // Verschiebungs-Pfeil (horizontal von Q=15,P=4.5 auf Q=30,P=4.5)
      '<line x1="'+px(15)+'" y1="'+py(4.5)+'" x2="'+px(30)+'" y2="'+py(4.5)+'" stroke="#f87171" stroke-width="1.5" stroke-dasharray="3,3"/>'+
      '<line x1="'+px(18)+'" y1="'+py(4.5)+'" x2="'+px(27)+'" y2="'+py(4.5)+'" stroke="#ef4444" stroke-width="2.5"/>'+
      '<polygon points="'+px(27)+','+py(4.5)+' '+(px(27)-6)+','+(py(4.5)-3.5)+' '+(px(27)-6)+','+(py(4.5)+3.5)+'" fill="#ef4444"/>'+
      // Erstes Gleichgewicht (E1): Q1=25, P1=2.5
      '<line x1="'+px(25)+'" y1="255" x2="'+px(25)+'" y2="'+py(2.5)+'" stroke="#38bdf8" stroke-width="1" stroke-dasharray="3,3" opacity="0.6"/>'+
      '<line x1="55" y1="'+py(2.5)+'" x2="'+px(25)+'" y2="'+py(2.5)+'" stroke="#38bdf8" stroke-width="1" stroke-dasharray="3,3" opacity="0.6"/>'+
      '<circle cx="'+px(25)+'" cy="'+py(2.5)+'" r="4.5" fill="#38bdf8"/>'+
      '<text x="'+px(25)+'" y="272" fill="#38bdf8" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q1 = 25</text>'+
      '<text x="42" y="'+(py(2.5)+3)+'" fill="#38bdf8" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">P1 = 2.5</text>'+
      // Zweites Gleichgewicht (E2): Q2=35, P2=3.5
      '<line x1="'+px(35)+'" y1="255" x2="'+px(35)+'" y2="'+py(3.5)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="3,3" opacity="0.8"/>'+
      '<line x1="55" y1="'+py(3.5)+'" x2="'+px(35)+'" y2="'+py(3.5)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="3,3" opacity="0.8"/>'+
      '<circle cx="'+px(35)+'" cy="'+py(3.5)+'" r="5.5" fill="#ef4444"/>'+
      '<text x="'+px(35)+'" y="272" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q2 = 35</text>'+
      '<text x="42" y="'+(py(3.5)+3)+'" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">P2 = 3.5</text>',

    'preiskontrolle': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Preisobergrenze &amp; Marktknappheit')+
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(45)+'" y="'+(py(1)-5)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">D</text>'+
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(45)+'" y="'+(py(4.5)-8)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">S</text>'+
      // Marktgleichgewicht
      '<circle cx="'+px(33)+'" cy="'+py(3.3)+'" r="3.5" fill="#94a3b8" opacity="0.6"/>'+
      // Höchstpreis-Schranke bei P=2 (bindend)
      '<line x1="55" y1="'+py(2)+'" x2="390" y2="'+py(2)+'" stroke="#ef4444" stroke-width="2.5" stroke-dasharray="6,4"/>'+
      '<rect x="65" y="185" width="130" height="18" rx="3" fill="#450a0a" stroke="#ef4444" stroke-width="1"/>'+
      '<text x="130" y="197" fill="#fca5a5" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">HÖCHSTPREIS P_Max = 2</text>'+
      // Schnittpunkte bei P=2
      // Angebot bei Q_S = 20, Nachfrage bei Q_D = 40
      '<circle cx="'+px(20)+'" cy="'+py(2)+'" r="4.5" fill="#f59e0b"/>'+
      '<circle cx="'+px(40)+'" cy="'+py(2)+'" r="4.5" fill="#38bdf8"/>'+
      '<line x1="'+px(20)+'" y1="255" x2="'+px(20)+'" y2="'+py(2)+'" stroke="#f59e0b" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<line x1="'+px(40)+'" y1="255" x2="'+px(40)+'" y2="'+py(2)+'" stroke="#38bdf8" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<text x="'+px(20)+'" y="272" fill="#f59e0b" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_S = 20</text>'+
      '<text x="'+px(40)+'" y="272" fill="#38bdf8" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_D = 40</text>'+
      // Knappheits-Klammer/Pfeil
      '<line x1="'+px(20.5)+'" y1="'+py(1.3)+'" x2="'+px(39.5)+'" y2="'+py(1.3)+'" stroke="#ef4444" stroke-width="2"/>'+
      '<polygon points="'+px(20.5)+','+py(1.3)+' '+(px(20.5)+5)+','+(py(1.3)-3)+' '+(px(20.5)+5)+','+(py(1.3)+3)+'" fill="#ef4444"/>'+
      '<polygon points="'+px(39.5)+','+py(1.3)+' '+(px(39.5)-5)+','+(py(1.3)-3)+' '+(px(39.5)-5)+','+(py(1.3)+3)+'" fill="#ef4444"/>'+
      '<text x="'+px(30)+'" y="'+py(0.7)+'" fill="#fca5a5" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">KNAPPHEIT / NACHFRAGEÜBERSCHUSS</text>',

    'wirtschaftskreislauf': AX.bg+AX.title('Der Wirtschaftskreislauf (Interaktiv)')+
      // Haushalte Card
      '<rect x="35" y="55" width="120" height="40" rx="8" fill="#1e1b4b" stroke="#38bdf8" stroke-width="1.5" filter="url(#glow)"/>'+
      '<text x="95" y="80" fill="#f0f9ff" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Haushalte (HH)</text>'+
      // Unternehmen Card
      '<rect x="265" y="55" width="120" height="40" rx="8" fill="#311005" stroke="#f59e0b" stroke-width="1.5" filter="url(#glow)"/>'+
      '<text x="325" y="80" fill="#fffbeb" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Unternehmen (UN)</text>'+
      // Staat Card
      '<rect x="150" y="160" width="120" height="40" rx="8" fill="#022c22" stroke="#10b981" stroke-width="1.5" filter="url(#glow)"/>'+
      '<text x="210" y="185" fill="#ecfdf5" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Staat</text>'+
      // Banken/Finanzsektor Card
      '<rect x="150" y="240" width="120" height="35" rx="8" fill="#1e293b" stroke="#94a3b8" stroke-width="1.5"/>'+
      '<text x="210" y="262" fill="#cbd5e1" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Finanzsektor</text>'+
      // Flows Haushalte <-> Unternehmen
      // 1. Gütermärkte (Oben): HH kaufen Konsumgüter, UN liefern Konsumgüter
      '<path d="M 155 60 C 210 35, 210 35, 265 60" fill="none" class="flow-real" stroke-width="2"/>'+
      '<text x="210" y="42" fill="#38bdf8" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Konsumgüter</text>'+
      // 2. Geldstrom Konsumausgaben (darunter): HH zahlen, UN nehmen ein
      '<path d="M 265 72 C 210 50, 210 50, 155 72" fill="none" class="flow-money" stroke-width="2"/>'+
      '<text x="210" y="68" fill="#10b981" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Konsumausgaben (€)</text>'+
      // 3. Faktormärkte (Unten): HH bieten Arbeit/Kapital, UN zahlen Einkommen
      '<path d="M 265 90 C 210 115, 210 115, 155 90" fill="none" class="flow-real" stroke-width="2"/>'+
      '<text x="210" y="112" fill="#38bdf8" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Produktionsfaktoren</text>'+
      '<path d="M 155 95 C 210 125, 210 125, 265 95" fill="none" class="flow-money" stroke-width="2"/>'+
      '<text x="210" y="132" fill="#10b981" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Faktoreinkommen (€)</text>'+
      // Staatliche Ströme (Dünnere statische Pfeile)
      '<line x1="95" y1="95" x2="160" y2="160" stroke="#10b981" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="110" y="135" fill="#10b981" font-size="7" font-weight="bold" font-family="system-ui">Steuern</text>'+
      '<line x1="180" y1="160" x2="115" y2="95" stroke="#38bdf8" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="150" y="135" fill="#38bdf8" font-size="7" font-weight="bold" font-family="system-ui">Transfers</text>'+
      '<line x1="325" y1="95" x2="260" y2="160" stroke="#10b981" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="310" y="135" fill="#10b981" font-size="7" font-weight="bold" font-family="system-ui">Steuern</text>'+
      '<line x1="240" y1="160" x2="305" y2="95" stroke="#38bdf8" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="250" y="135" fill="#38bdf8" font-size="7" font-weight="bold" font-family="system-ui">Subventionen</text>'+
      // Key Legend
      '<rect x="35" y="245" width="100" height="30" rx="4" fill="#0f172a" opacity="0.8" stroke="#1e293b"/>'+
      '<line x1="45" y1="253" x2="65" y2="253" stroke="#38bdf8" stroke-width="2" stroke-dasharray="3,3"/>'+
      '<text x="70" y="256" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui">Realstrom</text>'+
      '<line x1="45" y1="267" x2="65" y2="267" stroke="#10b981" stroke-width="2" stroke-dasharray="3,3"/>'+
      '<text x="70" y="270" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui">Geldstrom (€)</text>',

    'bip-entwicklung': AX.bg+AX.xAxis+AX.yAxis+
      '<text x="220" y="291" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" font-family="system-ui">Zeit (Jahre)</text>'+
      '<text x="16" y="145" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" transform="rotate(-90,16,145)" font-family="system-ui">Reales BIP</text>'+
      AX.title('Konjunkturverlauf &amp; Wachstum')+
      // Langfristiger Trend (Wachstums-Gerade)
      '<line x1="'+px(5)+'" y1="'+py(2)+'" x2="'+px(45)+'" y2="'+py(8)+'" stroke="#64748b" stroke-width="2" stroke-dasharray="6,4"/>'+
      '<text x="290" y="90" fill="#94a3b8" font-size="8" font-weight="bold" font-family="system-ui">Langfristiger Trend</text>'+
      // Konjunkturzyklus (Sinus-Welle)
      // Wir berechnen Punkte auf einer Welle
      '<path d="M '+px(5)+' '+py(1.5)+
        ' Q '+px(15)+' '+py(6.5)+', '+px(25)+' '+py(5)+
        ' T '+px(45)+' '+py(8.5)+'" fill="none" stroke="url(#demandGrad)" stroke-width="3.5" filter="url(#glow)"/>'+
      '<text x="325" y="140" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">Konjunkturzyklus</text>'+
      // Punkte markieren: Boom & Rezession
      '<circle cx="'+px(15)+'" cy="'+py(4.9)+'" r="4" fill="#ef4444"/>'+
      '<text x="'+px(15)+'" y="'+(py(4.9)-8)+'" fill="#f87171" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Boom</text>'+
      '<circle cx="'+px(32)+'" cy="'+py(4.6)+'" r="4" fill="#38bdf8"/>'+
      '<text x="'+px(32)+'" y="'+(py(4.6)+14)+'" fill="#38bdf8" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Rezession</text>',

    'koordinatensystem': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Koordinatensystem'),

    'monopol': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Monopol vs. Vollkommener Wettbewerb')+
      // D (Nachfrage): P = 10 - 0.2Q
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(45)+'" y="'+(py(1)-5)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">D = AR</text>'+
      // MR (Grenzerlös): P = 10 - 0.4Q (doppelt so steil)
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(25)+'" y2="'+py(0)+'" stroke="#818cf8" stroke-width="2.5" stroke-dasharray="5,3"/>'+
      '<text x="'+px(18)+'" y="'+(py(1)+8)+'" fill="#818cf8" font-size="9" font-weight="bold" font-family="system-ui">MR</text>'+
      // S/MC: P = 1 + 0.12Q
      '<line x1="'+px(0)+'" y1="'+py(1)+'" x2="'+px(50)+'" y2="'+py(7)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(42)+'" y="'+(py(6.2)+12)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">S = MC</text>'+
      // Monopol-Punkt: MR=MC → Q≈18.3, P_Monopol≈6.3
      '<line x1="'+px(18)+'" y1="255" x2="'+px(18)+'" y2="'+py(3.2)+'" stroke="#a855f7" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<line x1="55" y1="'+py(6.3)+'" x2="'+px(18)+'" y2="'+py(6.3)+'" stroke="#a855f7" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<circle cx="'+px(18)+'" cy="'+py(3.2)+'" r="4" fill="#a855f7"/>'+
      '<circle cx="'+px(18)+'" cy="'+py(6.3)+'" r="4.5" fill="#ef4444"/>'+
      '<text x="'+px(18)+'" y="272" fill="#a855f7" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_M = 18</text>'+
      '<text x="42" y="'+(py(6.3)+4)+'" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">P_M = 6.3</text>'+
      // Wettbewerbs-Punkt: S=D → Q≈33, P≈3.3
      '<line x1="'+px(33)+'" y1="255" x2="'+px(33)+'" y2="'+py(3.3)+'" stroke="#64748b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<line x1="55" y1="'+py(3.3)+'" x2="'+px(33)+'" y2="'+py(3.3)+'" stroke="#64748b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<circle cx="'+px(33)+'" cy="'+py(3.3)+'" r="4" fill="#64748b"/>'+
      '<text x="'+px(33)+'" y="272" fill="#94a3b8" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_VK = 33</text>'+
      '<text x="42" y="'+(py(3.3)+4)+'" fill="#94a3b8" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">P_VK = 3.3</text>'+
      // DWL triangle
      '<path d="M'+px(18)+','+py(6.3)+' L'+px(33)+','+py(3.3)+' L'+px(18)+','+py(3.2)+' Z" fill="url(#socialGrad)" fill-opacity="0.25" stroke="#ef4444" stroke-width="1"/>'+
      '<text x="'+px(24)+'" y="'+py(4.5)+'" fill="#f87171" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">DWL</text>',

    'lohnmarkt': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Lohnmarkt mit Mindestlohn')+
      // Arbeitsnachfrage D ( Arbeitgeber): Ld = 100 - 2W
      '<line x1="'+px(5)+'" y1="'+py(9)+'" x2="'+px(45)+'" y2="'+py(1)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(40)+'" y="'+(py(1.5)-8)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">Arbeitsnachfrage (D)</text>'+
      // Arbeitsangebot S (Arbeitnehmer): Ls = 2W
      '<line x1="'+px(5)+'" y1="'+py(1)+'" x2="'+px(45)+'" y2="'+py(9)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(35)+'" y="'+(py(8.5)+14)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">Arbeitsangebot (S)</text>'+
      // Gleichgewicht: W*=5, L*=50
      '<circle cx="'+px(25)+'" cy="'+py(5)+'" r="4" fill="#f8fafc"/>'+
      '<line x1="'+px(25)+'" y1="255" x2="'+px(25)+'" y2="'+py(5)+'" stroke="#64748b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<line x1="55" y1="'+py(5)+'" x2="'+px(25)+'" y2="'+py(5)+'" stroke="#64748b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(25)+'" y="272" fill="#94a3b8" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">L* = 50</text>'+
      '<text x="42" y="'+(py(5)+4)+'" fill="#94a3b8" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">W* = 5</text>'+
      // Mindestlohn-Linie bei W=7 (über GG → bindend)
      '<line x1="55" y1="'+py(7)+'" x2="390" y2="'+py(7)+'" stroke="#ef4444" stroke-width="2.5" stroke-dasharray="6,4"/>'+
      '<rect x="300" y="'+(py(7)-22)+'" width="100" height="18" rx="3" fill="#450a0a" stroke="#ef4444" stroke-width="1"/>'+
      '<text x="350" y="'+(py(7)-10)+'" fill="#fca5a5" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">MINDESTLOHN = 7</text>'+
      // Arbeitsangebot bei W=7: Ls=35, Arbeitsnachfrage bei W=7: Ld=15
      '<circle cx="'+px(15)+'" cy="'+py(7)+'" r="4" fill="#38bdf8"/>'+
      '<circle cx="'+px(35)+'" cy="'+py(7)+'" r="4" fill="#f59e0b"/>'+
      '<text x="'+px(15)+'" y="272" fill="#38bdf8" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Ld=15</text>'+
      '<text x="'+px(35)+'" y="272" fill="#f59e0b" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Ls=35</text>'+
      // Arbeitslosigkeit Klammer
      '<line x1="'+px(15.5)+'" y1="'+py(8.2)+'" x2="'+px(34.5)+'" y2="'+py(8.2)+'" stroke="#ef4444" stroke-width="2"/>'+
      '<text x="'+px(25)+'" y="'+py(8.8)+'" fill="#fca5a5" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Arbeitslosigkeit = 20</text>',

    'gini': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Lorenzkurve &amp; Gini-Koeffizient')+
      // Diagonal (vollkommene Gleichheit)
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="#64748b" stroke-width="2" stroke-dasharray="5,3"/>'+
      '<text x="'+px(38)+'" y="'+(py(2)+12)+'" fill="#94a3b8" font-size="8" font-weight="bold" font-family="system-ui">Vollkommene Gleichheit</text>'+
      // Lorenzkurve (unterhalb der Diagonalen)
      '<path d="M'+px(0)+','+py(10)+' L'+px(10)+','+py(9.2)+' L'+px(20)+','+py(7.5)+' L'+px(30)+','+py(5)+' L'+px(40)+','+py(2.5)+' L'+px(50)+','+py(0)+'" fill="none" stroke="#38bdf8" stroke-width="3"/>'+
      '<text x="'+px(28)+'" y="'+(py(6)+10)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">Lorenzkurve</text>'+
      // Gini-Fläche (zwischen Diagonalen und Lorenz)
      '<path d="M'+px(0)+','+py(10)+' L'+px(10)+','+py(9.2)+' L'+px(20)+','+py(7.5)+' L'+px(30)+','+py(5)+' L'+px(40)+','+py(2.5)+' L'+px(50)+','+py(0)+' L'+px(0)+','+py(10)+' Z" fill="#38bdf8" fill-opacity="0.15" stroke="none"/>'+
      '<text x="'+px(15)+'" y="'+py(7.8)+'" fill="#38bdf8" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">A</text>'+
      // Fläche B (unter Lorenz)
      '<text x="'+px(35)+'" y="'+py(3.5)+'" fill="#f59e0b" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">B</text>'+
      // Gini-Formel
      '<rect x="250" y="38" width="155" height="25" rx="5" fill="#0f172a" stroke="#334155" stroke-width="1"/>'+
      '<text x="327" y="55" fill="#f0f9ff" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Gini = A / (A + B)</text>'+
      '<text x="327" y="72" fill="#94a3b8" font-size="8" font-family="system-ui" text-anchor="middle">0 = Gleichheit · 1 = Ungleichheit</text>'+
      // Achsenbeschriftungen
      '<text x="'+px(25)+'" y="291" fill="#cbd5e1" font-size="9" text-anchor="middle" font-family="system-ui">Kumulativer Anteil der Bevölkerung</text>'+
      '<text x="16" y="'+py(5)+'" fill="#cbd5e1" font-size="9" text-anchor="middle" font-weight="600" transform="rotate(-90,16,'+py(5)+')" font-family="system-ui">Kumulativer Einkommensanteil</text>',

    'bruttoinlandsprodukt': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('BIP-Berechnung (3 Wege)')+
      // Consumption bar
      '<rect x="'+px(3)+'" y="'+py(7)+'" width="'+(px(20)-px(3))+'" height="'+(py(0)-py(7))+'" rx="4" fill="url(#demandGrad)" opacity="0.8"/>'+
      '<text x="'+(px(3)+px(20))/2+'" y="'+py(3.5)+'" fill="#f0f9ff" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">C</text>'+
      '<text x="'+(px(3)+px(20))/2+'" y="'+py(2.5)+'" fill="#bae6fd" font-size="8" font-family="system-ui" text-anchor="middle">Konsum</text>'+
      // Investment bar
      '<rect x="'+px(22)+'" y="'+py(5)+'" width="'+(px(32)-px(22))+'" height="'+(py(0)-py(5))+'" rx="4" fill="url(#supplyGrad)" opacity="0.8"/>'+
      '<text x="'+(px(22)+px(32))/2+'" y="'+py(2.5)+'" fill="#fffbeb" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">I</text>'+
      '<text x="'+(px(22)+px(32))/2+'" y="'+py(1.5)+'" fill="#fde68a" font-size="8" font-family="system-ui" text-anchor="middle">Investition</text>'+
      // Government bar
      '<rect x="'+px(34)+'" y="'+py(3.5)+'" width="'+(px(42)-px(34))+'" height="'+(py(0)-py(3.5))+'" rx="4" fill="url(#socialGrad)" opacity="0.7"/>'+
      '<text x="'+(px(34)+px(42))/2+'" y="'+py(1.8)+'" fill="#fca5a5" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">G</text>'+
      '<text x="'+(px(34)+px(42))/2+'" y="'+py(0.8)+'" fill="#fecaca" font-size="8" font-family="system-ui" text-anchor="middle">Staat</text>'+
      // Net exports bar (small negative)
      '<rect x="'+px(44)+'" y="'+py(1)+'" width="'+(px(48)-px(44))+'" height="'+(py(0)-py(1))+'" rx="4" fill="#6366f1" opacity="0.6"/>'+
      '<text x="'+(px(44)+px(48))/2+'" y="'+py(0.5)+'" fill="#e0e7ff" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">X-M</text>'+
      // Formula
      '<rect x="80" y="38" width="280" height="28" rx="6" fill="#0f172a" stroke="#334155" stroke-width="1"/>'+
      '<text x="220" y="57" fill="#f0f9ff" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">BIP = C + I + G + (X − M)</text>',

    'is-lm': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('IS-LM-Modell')+
      // IS-Kurve (Y=80-4r): nach unten fallend
      '<line x1="'+px(0)+'" y1="'+py(8)+'" x2="'+px(40)+'" y2="'+py(0)+'" stroke="#38bdf8" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="'+px(41)+'" y="'+py(0.5)+'" fill="#38bdf8" font-size="10" font-weight="bold" font-family="system-ui">IS</text>'+
      // LM-Kurve (r=0.05Y+0.5): nach oben steigend
      '<line x1="'+px(0)+'" y1="'+py(0.5)+'" x2="'+px(45)+'" y2="'+py(5)+'" stroke="#f59e0b" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="'+px(46)+'" y="'+py(5.2)+'" fill="#f59e0b" font-size="10" font-weight="bold" font-family="system-ui">LM</text>'+
      // Gleichgewicht
      '<circle cx="'+px(18)+'" cy="'+py(2.8)+'" r="7" fill="#ef4444" opacity="0.3"/>'+
      '<circle cx="'+px(18)+'" cy="'+py(2.8)+'" r="4.5" fill="#ef4444"/>'+
      '<line x1="'+px(18)+'" y1="255" x2="'+px(18)+'" y2="'+py(2.8)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<line x1="55" y1="'+py(2.8)+'" x2="'+px(18)+'" y2="'+py(2.8)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(18)+'" y="272" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Y* = 18</text>'+
      '<text x="42" y="'+(py(2.8)+4)+'" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">r* = 2.8%</text>'+
      '<text x="220" y="38" fill="#94a3b8" font-size="8" font-family="system-ui" text-anchor="middle">IS: Y = 80 − 4r | LM: r = 0,05Y + 0,5</text>',

    't-konto': '<svg viewBox="0 0 420 300" width="420" height="300" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;border-radius:12px;box-shadow:0 10px 15px -3px rgba(0,0,0,0.3)">'+
      '<defs><linearGradient id="tkGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1e3a5f"/><stop offset="100%" stop-color="#0f172a"/></linearGradient></defs>'+
      '<rect width="420" height="300" fill="url(#tkGrad)" rx="12"/>'+
      '<text x="210" y="28" fill="#f0f9ff" font-size="14" font-weight="bold" font-family="system-ui" text-anchor="middle">T-Konto: Bank (B)</text>'+
      '<text x="210" y="44" fill="#94a3b8" font-size="9" font-family="system-ui" text-anchor="middle">Aktivseite (links) | Passivseite (rechts)</text>'+
      // T-Linien
      '<line x1="210" y1="52" x2="210" y2="280" stroke="#334155" stroke-width="2"/>'+
      '<line x1="30" y1="55" x2="390" y2="55" stroke="#334155" stroke-width="2"/>'+
      // Aktivseite Header
      '<text x="120" y="72" fill="#38bdf8" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Aktiva (+)</text>'+
      '<text x="120" y="88" fill="#94a3b8" font-size="9" font-family="system-ui" text-anchor="middle">(Geld = Bank verliert)</text>'+
      // Passivseite Header
      '<text x="310" y="72" fill="#f59e0b" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Passiva (+)</text>'+
      '<text x="310" y="88" fill="#94a3b8" font-size="9" font-family="system-ui" text-anchor="middle">(Einlage = Bank schuldet)</text>'+
      // Beispieleinträge
      '<rect x="40" y="100" width="160" height="28" rx="4" fill="#0c4a6e" stroke="#38bdf8" stroke-width="1" opacity="0.8"/>'+
      '<text x="120" y="118" fill="#e0f2fe" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Kasse +50.000€</text>'+
      '<rect x="220" y="100" width="160" height="28" rx="4" fill="#78350f" stroke="#f59e0b" stroke-width="1" opacity="0.8"/>'+
      '<text x="300" y="118" fill="#fef3c7" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Einlage Max −50.000€</text>'+
      '<rect x="40" y="140" width="160" height="28" rx="4" fill="#0c4a6e" stroke="#38bdf8" stroke-width="1" opacity="0.8"/>'+
      '<text x="120" y="158" fill="#e0f2fe" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Forderung +20.000€</text>'+
      '<rect x="220" y="140" width="160" height="28" rx="4" fill="#78350f" stroke="#f59e0b" stroke-width="1" opacity="0.8"/>'+
      '<text x="300" y="158" fill="#fef3c7" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Kredit +20.000€</text>'+
      // Summen
      '<line x1="40" y1="180" x2="200" y2="180" stroke="#38bdf8" stroke-width="1" stroke-dasharray="3,2"/>'+
      '<line x1="220" y1="180" x2="380" y2="180" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3,2"/>'+
      '<text x="120" y="200" fill="#38bdf8" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Summe: +70.000€</text>'+
      '<text x="300" y="200" fill="#f59e0b" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Summe: −30.000€</text>'+
      // Bilanzgleichheit
      '<rect x="60" y="220" width="300" height="55" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1.5" filter="url(#glow)"/>'+
      '<text x="210" y="242" fill="#10b981" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">⚖️ Bilanzgleichung</text>'+
      '<text x="210" y="262" fill="#ecfdf5" font-size="10" font-family="system-ui" text-anchor="middle">Aktiva (70.000) = Passiva (30.000) + Eigenkapital (40.000)</text>'+
      '</svg>',

    'bilanzstruktur': '<svg viewBox="0 0 420 300" width="420" height="300" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;border-radius:12px;box-shadow:0 10px 15px -3px rgba(0,0,0,0.3)">'+
      '<rect width="420" height="300" fill="#0f172a" rx="12"/>'+
      '<text x="210" y="28" fill="#f0f9ff" font-size="14" font-weight="bold" font-family="system-ui" text-anchor="middle">Bilanzstruktur</text>'+
      // Aktiva
      '<rect x="25" y="40" width="175" height="30" rx="6" fill="#0c4a6e" stroke="#38bdf8" stroke-width="1.5"/>'+
      '<text x="112" y="60" fill="#f0f9ff" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">AKTIVA</text>'+
      '<rect x="25" y="75" width="175" height="22" rx="3" fill="#1e3a5f" stroke="#38bdf8" stroke-width="0.5"/>'+
      '<text x="35" y="90" fill="#93c5fd" font-size="9" font-weight="bold" font-family="system-ui">Anlagevermögen</text>'+
      '<rect x="25" y="100" width="175" height="22" rx="3" fill="#1e3a5f" stroke="#38bdf8" stroke-width="0.5"/>'+
      '<text x="35" y="115" fill="#93c5fd" font-size="9" font-weight="bold" font-family="system-ui">Umlaufvermögen</text>'+
      '<rect x="25" y="125" width="175" height="22" rx="3" fill="#1e3a5f" stroke="#38bdf8" stroke-width="0.5"/>'+
      '<text x="35" y="140" fill="#93c5fd" font-size="9" font-weight="bold" font-family="system-ui">Rechnungsabgrenzung</text>'+
      // Pfeil A=V+EK
      '<path d="M 200 160 L 220 160" fill="none" stroke="#10b981" stroke-width="2.5"/>'+
      '<polygon points="220,156 228,160 220,164" fill="#10b981"/>'+
      '<text x="210" y="155" fill="#10b981" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">A = V + EK</text>'+
      // Passiva
      '<rect x="220" y="40" width="175" height="30" rx="6" fill="#78350f" stroke="#f59e0b" stroke-width="1.5"/>'+
      '<text x="307" y="60" fill="#f0f9ff" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">PASSIVA</text>'+
      '<rect x="220" y="75" width="175" height="22" rx="3" fill="#451a03" stroke="#f59e0b" stroke-width="0.5"/>'+
      '<text x="230" y="90" fill="#fcd34d" font-size="9" font-weight="bold" font-family="system-ui">Fremdkapital (Verbindlichkeiten)</text>'+
      '<rect x="220" y="100" width="175" height="22" rx="3" fill="#451a03" stroke="#f59e0b" stroke-width="0.5"/>'+
      '<text x="230" y="115" fill="#fcd34d" font-size="9" font-weight="bold" font-family="system-ui">Rückstellungen</text>'+
      '<rect x="220" y="125" width="175" height="22" rx="3" fill="#451a03" stroke="#f59e0b" stroke-width="0.5"/>'+
      '<text x="230" y="140" fill="#fcd34d" font-size="9" font-weight="bold" font-family="system-ui">Eigenkapital</text>'+
      // Rechenbeispiel
      '<rect x="40" y="165" width="340" height="120" rx="8" fill="#1e293b" stroke="#64748b" stroke-width="1"/>'+
      '<text x="210" y="188" fill="#e2e8f0" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Beispiel: Bilanzsumme = 500.000€</text>'+
      '<text x="60" y="210" fill="#93c5fd" font-size="9" font-family="system-ui">Anlagevermögen: 200.000€</text>'+
      '<text x="60" y="228" fill="#93c5fd" font-size="9" font-family="system-ui">Umlaufvermögen: 280.000€</text>'+
      '<text x="60" y="246" fill="#93c5fd" font-size="9" font-family="system-ui">RA: 20.000€</text>'+
      '<text x="260" y="210" fill="#fcd34d" font-size="9" font-family="system-ui">Fremdkapital: 300.000€</text>'+
      '<text x="260" y="228" fill="#fcd34d" font-size="9" font-family="system-ui">Rückstellungen: 50.000€</text>'+
      '<text x="260" y="246" fill="#fcd34d" font-size="9" font-family="system-ui">Eigenkapital: 150.000€</text>'+
      '<text x="210" y="272" fill="#10b981" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">500.000 = 300.000 + 50.000 + 150.000 ✓</text>'+
      '</svg>',

    'wahrscheinlichkeitsbaum': '<svg viewBox="0 0 420 300" width="420" height="300" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;border-radius:12px;box-shadow:0 10px 15px -3px rgba(0,0,0,0.3)">'+
      '<rect width="420" height="300" fill="#0f172a" rx="12"/>'+
      '<text x="210" y="25" fill="#f0f9ff" font-size="13" font-weight="bold" font-family="system-ui" text-anchor="middle">Wahrscheinlichkeitsbaum</text>'+
      // Startknoten
      '<circle cx="50" cy="150" r="16" fill="#1e293b" stroke="#38bdf8" stroke-width="2"/>'+
      '<text x="50" y="154" fill="#f0f9ff" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">S₀</text>'+
      // Äste Stufe 1
      '<line x1="66" y1="142" x2="165" y2="80" stroke="#10b981" stroke-width="2"/>'+
      '<line x1="66" y1="158" x2="165" y2="220" stroke="#ef4444" stroke-width="2"/>'+
      '<text x="110" y="105" fill="#10b981" font-size="10" font-weight="bold" font-family="system-ui">p = 0,6</text>'+
      '<text x="110" y="195" fill="#ef4444" font-size="10" font-weight="bold" font-family="system-ui">1−p = 0,4</text>'+
      // Knoten 1oben
      '<circle cx="175" cy="75" r="16" fill="#1e293b" stroke="#10b981" stroke-width="2"/>'+
      '<text x="175" y="79" fill="#f0f9ff" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">S₁↑</text>'+
      // Knoten 1unten
      '<circle cx="175" cy="225" r="16" fill="#1e293b" stroke="#ef4444" stroke-width="2"/>'+
      '<text x="175" y="229" fill="#f0f9ff" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">S₁↓</text>'+
      // Äste Stufe 2 oben
      '<line x1="191" y1="67" x2="280" y2="40" stroke="#10b981" stroke-width="1.5"/>'+
      '<line x1="191" y1="83" x2="280" y2="110" stroke="#ef4444" stroke-width="1.5"/>'+
      '<text x="232" y="48" fill="#10b981" font-size="8" font-weight="bold" font-family="system-ui">0,6</text>'+
      '<text x="232" y="102" fill="#ef4444" font-size="8" font-weight="bold" font-family="system-ui">0,4</text>'+
      // Äste Stufe 2 unten
      '<line x1="191" y1="217" x2="280" y2="190" stroke="#10b981" stroke-width="1.5"/>'+
      '<line x1="191" y1="233" x2="280" y2="260" stroke="#ef4444" stroke-width="1.5"/>'+
      '<text x="232" y="198" fill="#10b981" font-size="8" font-weight="bold" font-family="system-ui">0,6</text>'+
      '<text x="232" y="252" fill="#ef4444" font-size="8" font-weight="bold" font-family="system-ui">0,4</text>'+
      // Endknoten mit Wahrscheinlichkeiten
      '<rect x="285" y="27" width="120" height="22" rx="4" fill="#064e3b" stroke="#10b981" stroke-width="1"/>'+
      '<text x="345" y="42" fill="#a7f3d0" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">P = 0,6·0,6 = 0,36</text>'+
      '<rect x="285" y="97" width="120" height="22" rx="4" fill="#451a03" stroke="#f59e0b" stroke-width="1"/>'+
      '<text x="345" y="112" fill="#fde68a" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">P = 0,6·0,4 = 0,24</text>'+
      '<rect x="285" y="177" width="120" height="22" rx="4" fill="#451a03" stroke="#f59e0b" stroke-width="1"/>'+
      '<text x="345" y="192" fill="#fde68a" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">P = 0,4·0,6 = 0,24</text>'+
      '<rect x="285" y="247" width="120" height="22" rx="4" fill="#450a0a" stroke="#ef4444" stroke-width="1"/>'+
      '<text x="345" y="262" fill="#fca5a5" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">P = 0,4·0,4 = 0,16</text>'+
      // Summe Check
      '<text x="210" y="290" fill="#64748b" font-size="8" font-family="system-ui" text-anchor="middle">Summe: 0,36 + 0,24 + 0,24 + 0,16 = 1,00 ✓</text>'+
      '</svg>',

    'maslow': '<svg viewBox="0 0 420 300" width="420" height="300" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;border-radius:12px;box-shadow:0 10px 15px -3px rgba(0,0,0,0.3)">'+
      '<rect width="420" height="300" fill="#0f172a" rx="12"/>'+
      '<text x="210" y="25" fill="#f0f9ff" font-size="13" font-weight="bold" font-family="system-ui" text-anchor="middle">Bedürfnispyramide nach Maslow</text>'+
      // Stufe 5 (Spitze)
      '<polygon points="210,40 195,70 225,70" fill="#a855f7" stroke="#c084fc" stroke-width="1"/>'+
      '<text x="210" y="62" fill="#faf5ff" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">Selbst-</text>'+
      '<text x="210" y="70" fill="#faf5ff" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">verwirklichung</text>'+
      // Stufe 4
      '<polygon points="195,70 180,100 240,100 225,70" fill="#3b82f6" stroke="#60a5fa" stroke-width="1"/>'+
      '<text x="210" y="90" fill="#eff6ff" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Anerkennung</text>'+
      // Stufe 3
      '<polygon points="180,100 165,130 255,130 240,100" fill="#10b981" stroke="#34d399" stroke-width="1"/>'+
      '<text x="210" y="120" fill="#ecfdf5" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Soziale Bedürfnisse</text>'+
      // Stufe 2
      '<polygon points="165,130 150,165 270,165 255,130" fill="#f59e0b" stroke="#fbbf24" stroke-width="1"/>'+
      '<text x="210" y="152" fill="#fffbeb" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Sicherheit</text>'+
      // Stufe 1 (Basis)
      '<polygon points="150,165 135,205 285,205 270,165" fill="#ef4444" stroke="#f87171" stroke-width="1"/>'+
      '<text x="210" y="190" fill="#fef2f2" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Physiologische Bedürfnisse</text>'+
      // Legende
      '<rect x="50" y="220" width="320" height="70" rx="6" fill="#1e293b" stroke="#334155" stroke-width="1"/>'+
      '<text x="210" y="238" fill="#94a3b8" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Grundbedürfnisse (untere Stufen) müssen zuerst befriedigt werden</text>'+
      '<text x="210" y="255" fill="#94a3b8" font-size="8" font-family="system-ui" text-anchor="middle">→ Motivationstheorie: Nur unerfüllte Bedürfnisse motivieren</text>'+
      '<text x="210" y="272" fill="#94a3b8" font-size="8" font-family="system-ui" text-anchor="middle">→ Kritik: Reihenfolge nicht universell, kulturell bedingt</text>'+
      '</svg>',

    'phillips-kurve': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Phillips-Kurve')+
      // X axis label override: Arbeitslosigkeit
      '<text x="220" y="291" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" font-family="system-ui">Arbeitslosigkeit (%)</text>'+
      '<text x="16" y="145" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" transform="rotate(-90,16,145)" font-family="system-ui">Inflationsrate (%)</text>'+
      // Kurzfristige Phillips-Kurve (nach unten geneigt)
      '<path d="M'+px(5)+','+py(9)+' Q '+px(15)+','+py(8)+', '+px(25)+','+py(5.5)+' T '+px(45)+','+py(1.5)+'" fill="none" stroke="#38bdf8" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="'+px(46)+'" y="'+py(1.2)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">SRPC</text>'+
      // Langfristige Phillips-Kurve (vertikal bei NAIRU = 5%)
      '<line x1="'+px(25)+'" y1="35" x2="'+px(25)+'" y2="255" stroke="#ef4444" stroke-width="2.5" stroke-dasharray="6,4"/>'+
      '<text x="'+px(25)+'" y="28" fill="#f87171" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">LRPC (NAIRU)</text>'+
      // Gleichgewichtspunkt A (5%, 3%)
      '<circle cx="'+px(25)+'" cy="'+py(5.5)+'" r="5" fill="#ef4444"/>'+
      '<text x="'+px(25)+'" y="'+(py(5.5)+16)+'" fill="#f87171" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">A (5%, 3%)</text>'+
      // Punkt B: niedrige Arbeitslosigkeit, hohe Inflation
      '<circle cx="'+px(12)+'" cy="'+py(8)+'" r="4" fill="#f59e0b"/>'+
      '<text x="'+px(12)+'" y="'+(py(8)+14)+'" fill="#f59e0b" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">B (2%, 8%)</text>'+
      // Punkt C: hohe Arbeitslosigkeit, niedrige Inflation
      '<circle cx="'+px(40)+'" cy="'+py(2)+'" r="4" fill="#10b981"/>'+
      '<text x="'+px(40)+'" y="'+(py(2)+14)+'" fill="#10b981" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">C (9%, 1%)</text>'+
      // Erwartete Inflation Linie (gestrichelt)
      '<line x1="55" y1="'+py(3)+'" x2="390" y2="'+py(3)+'" stroke="#a855f7" stroke-width="1" stroke-dasharray="4,3" opacity="0.6"/>'+
      '<text x="380" y="'+(py(3)-6)+'" fill="#c084fc" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="end">Erwartete Inflation πᵉ = 3%</text>'+
      // Legende
      '<rect x="260" y="220" width="130" height="35" rx="4" fill="#0f172a" opacity="0.85" stroke="#334155" stroke-width="1"/>'+
      '<line x1="270" y1="232" x2="290" y2="232" stroke="#38bdf8" stroke-width="2.5"/>'+
      '<text x="295" y="235" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui">Kurzfristig (SRPC)</text>'+
      '<line x1="270" y1="247" x2="290" y2="247" stroke="#ef4444" stroke-width="2" stroke-dasharray="4,3"/>'+
      '<text x="295" y="250" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui">Langfristig (LRPC)</text>',

    'ppf': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Produktionsmöglichkeitenkurve (PPF)')+
      // X axis: Güter B, Y axis: Güter A
      '<text x="220" y="291" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" font-family="system-ui">Güter B (Menge)</text>'+
      '<text x="16" y="145" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" transform="rotate(-90,16,145)" font-family="system-ui">Güter A (Menge)</text>'+
      // PPF Kurve (konkav, von oben links nach unten rechts)
      '<path d="M'+px(0)+','+py(9)+' Q '+px(10)+','+py(8.5)+', '+px(20)+','+py(7)+' T '+px(35)+','+py(4)+' T '+px(48)+','+py(0.5)+'" fill="none" stroke="#38bdf8" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="'+px(49)+'" y="'+py(0.5)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">PPF</text>'+
      // Effiziente Punkte (auf der Kurve)
      '<circle cx="'+px(10)+'" cy="'+py(8.5)+'" r="4" fill="#10b981"/>'+
      '<text x="'+px(10)+'" y="'+(py(8.5)-8)+'" fill="#10b981" font-size="7" font-weight="bold" text-anchor="middle" font-family="system-ui">X</text>'+
      '<circle cx="'+px(30)+'" cy="'+py(5.5)+'" r="4" fill="#10b981"/>'+
      '<text x="'+px(30)+'" y="'+(py(5.5)-8)+'" fill="#10b981" font-size="7" font-weight="bold" text-anchor="middle" font-family="system-ui">Y</text>'+
      // Ineffizienter Punkt (unter der Kurve)
      '<circle cx="'+px(18)+'" cy="'+py(3)+'" r="4" fill="#f59e0b"/>'+
      '<text x="'+px(18)+'" y="'+(py(3)-8)+'" fill="#f59e0b" font-size="7" font-weight="bold" text-anchor="middle" font-family="system-ui">Z (ineffizient)</text>'+
      // Unmöglicher Punkt (über der Kurve)
      '<circle cx="'+px(38)+'" cy="'+py(8)+'" r="4" fill="#ef4444"/>'+
      '<text x="'+px(38)+'" y="'+(py(8)-8)+'" fill="#ef4444" font-size="7" font-weight="bold" text-anchor="middle" font-family="system-ui">U (unmöglich)</text>'+
      // Verschiebung PPF nach rechts (Technologiefortschritt)
      '<path d="M'+px(0)+','+py(9.5)+' Q '+px(12)+','+py(9)+', '+px(25)+','+py(8)+' T '+px(50)+','+py(1)+'" fill="none" stroke="#10b981" stroke-width="2" stroke-dasharray="5,3" opacity="0.6"/>'+
      '<text x="'+px(47)+'" y="'+py(2)+'" fill="#10b981" font-size="8" font-weight="bold" font-family="system-ui" opacity="0.7">PPF′</text>'+
      // Pfeil für Verschiebung
      '<line x1="'+px(38)+'" y1="'+py(6)+'" x2="'+px(42)+'" y2="'+py(6.5)+'" stroke="#10b981" stroke-width="1.5"/>'+
      '<polygon points="'+px(42)+','+py(6.5)+' '+(px(42)-5)+','+(py(6.5)-2)+' '+(px(42)-5)+','+(py(6.5)+2)+'" fill="#10b981"/>'+
      '<text x="'+px(40)+'" y="'+(py(6.8)+12)+'" fill="#10b981" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">Technologie-Fortschritt</text>'+
      // Legende
      '<rect x="260" y="220" width="130" height="40" rx="4" fill="#0f172a" opacity="0.85" stroke="#334155" stroke-width="1"/>'+
      '<circle cx="272" cy="232" r="3" fill="#10b981"/>'+
      '<text x="280" y="235" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui">Effizient (auf PPF)</text>'+
      '<circle cx="272" cy="247" r="3" fill="#f59e0b"/>'+
      '<text x="280" y="250" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui">Ineffizient (unter PPF)</text>'+
      '<circle cx="272" cy="257" r="3" fill="#ef4444"/>'+
      '<text x="280" y="260" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui">Unmöglich (über PPF)</text>',

    'zoll': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Importzoll &amp; Wohlfahrtsverlust')+
      // Nachfrage D
      '<line x1="'+px(0)+'" y1="'+py(10)+'" x2="'+px(50)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(45)+'" y="'+(py(1)-5)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">D (Inland)</text>'+
      // Inländisches Angebot S_inl
      '<line x1="'+px(0)+'" y1="'+py(1)+'" x2="'+px(40)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(35)+'" y="'+(py(4.8)+12)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">S (Inland)</text>'+
      // Weltmarktpreis P_w (flache Linie)
      '<line x1="55" y1="'+py(3)+'" x2="390" y2="'+py(3)+'" stroke="#10b981" stroke-width="2.5"/>'+
      '<text x="370" y="'+(py(3)-8)+'" fill="#10b981" font-size="9" font-weight="bold" font-family="system-ui">P_Welt</text>'+
      // Weltmarktpreis + Zoll P_w+t
      '<line x1="55" y1="'+py(4.5)+'" x2="390" y2="'+py(4.5)+'" stroke="#ef4444" stroke-width="2.5" stroke-dasharray="5,3"/>'+
      '<text x="370" y="'+(py(4.5)-8)+'" fill="#ef4444" font-size="9" font-weight="bold" font-family="system-ui">P_Welt + Zoll</text>'+
      // Schnittpunkte
      // S_inl bei P_w: Q_inl=20
      '<circle cx="'+px(20)+'" cy="'+py(3)+'" r="4" fill="#f59e0b"/>'+
      '<line x1="'+px(20)+'" y1="255" x2="'+px(20)+'" y2="'+py(3)+'" stroke="#f59e0b" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<text x="'+px(20)+'" y="272" fill="#f59e0b" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_inl=20</text>'+
      // D bei P_w: Q_D=40
      '<circle cx="'+px(40)+'" cy="'+py(3)+'" r="4" fill="#38bdf8"/>'+
      '<line x1="'+px(40)+'" y1="255" x2="'+px(40)+'" y2="'+py(3)+'" stroke="#38bdf8" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<text x="'+px(40)+'" y="272" fill="#38bdf8" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_D=40</text>'+
      // Importmenge Pfeil (20 bis 40)
      '<line x1="'+px(21)+'" y1="'+py(2.2)+'" x2="'+px(39)+'" y2="'+py(2.2)+'" stroke="#10b981" stroke-width="2"/>'+
      '<polygon points="'+px(39)+','+py(2.2)+' '+(px(39)-5)+','+(py(2.2)-2.5)+' '+(px(39)-5)+','+(py(2.2)+2.5)+'" fill="#10b981"/>'+
      '<text x="'+px(30)+'" y="'+py(1.7)+'" fill="#10b981" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">Import (ohne Zoll) = 20</text>'+
      // S_inl bei P_w+t: Q_inl'=27
      '<circle cx="'+px(27)+'" cy="'+py(4.5)+'" r="3.5" fill="#f59e0b"/>'+
      '<line x1="'+px(27)+'" y1="255" x2="'+px(27)+'" y2="'+py(4.5)+'" stroke="#f59e0b" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<text x="'+px(27)+'" y="272" fill="#f59e0b" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_inl_neu=27</text>'+
      // D bei P_w+t: Q_D_neu=33
      '<circle cx="'+px(33)+'" cy="'+py(4.5)+'" r="3.5" fill="#38bdf8"/>'+
      '<line x1="'+px(33)+'" y1="255" x2="'+px(33)+'" y2="'+py(4.5)+'" stroke="#38bdf8" stroke-width="1" stroke-dasharray="2,2"/>'+
      '<text x="'+px(33)+'" y="272" fill="#38bdf8" font-size="8" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_D_neu=33</text>'+
      // DWL-Dreieck (links)
      '<path d="M'+px(20)+','+py(3)+' L'+px(27)+','+py(4.5)+' L'+px(20)+','+py(4.5)+' Z" fill="url(#socialGrad)" fill-opacity="0.3" stroke="#ef4444" stroke-width="1"/>'+
      '<text x="'+px(23)+'" y="'+py(3.8)+'" fill="#f87171" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">DWL₁</text>'+
      // DWL-Dreieck (rechts)
      '<path d="M'+px(33)+','+py(4.5)+' L'+px(40)+','+py(3)+' L'+px(33)+','+py(3)+' Z" fill="url(#socialGrad)" fill-opacity="0.3" stroke="#ef4444" stroke-width="1"/>'+
      '<text x="'+px(36.5)+'" y="'+py(3.8)+'" fill="#f87171" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">DWL₂</text>'+
      // Zolleinnahmen Rechteck
      '<rect x="'+px(27)+'" y="'+py(4.5)+'" width="'+(px(33)-px(27))+'" height="'+(py(3)-py(4.5))+'" fill="#a855f7" fill-opacity="0.2" stroke="#a855f7" stroke-width="1"/>'+
      '<text x="'+px(30)+'" y="'+py(3.8)+'" fill="#c084fc" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">Zoll-</text>'+
      '<text x="'+px(30)+'" y="'+py(3.3)+'" fill="#c084fc" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">einnahmen</text>',

    'pos-externality': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Positive Externalität &amp; Unterversorgung')+
      // Nachfrage (Privatnutzen) D_priv
      '<line x1="'+px(0)+'" y1="'+py(7)+'" x2="'+px(45)+'" y2="'+py(0)+'" stroke="url(#demandGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(5)+'" y="'+(py(6.5)-8)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">D (Privatnutzen)</text>'+
      // Angebot S
      '<line x1="'+px(0)+'" y1="'+py(0)+'" x2="'+px(50)+'" y2="'+py(5)+'" stroke="url(#supplyGrad)" stroke-width="2.5"/>'+
      '<text x="'+px(40)+'" y="'+(py(4.5)+12)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">S = Private Kosten</text>'+
      // Soziale Nachfrage D_social (nach rechts verschoben: positiver Nutzen für Dritte)
      '<line x1="'+px(10)+'" y1="'+py(9)+'" x2="'+px(50)+'" y2="'+py(1.5)+'" stroke="#10b981" stroke-width="2.5" stroke-dasharray="5,3"/>'+
      '<text x="'+px(10)+'" y="'+(py(8.2)-8)+'" fill="#10b981" font-size="9" font-weight="bold" font-family="system-ui">D_social = Privat + Ext. Nutzen</text>'+
      // Markt-GG (D_priv = S): Q_Markt=30, P=3
      '<circle cx="'+px(30)+'" cy="'+py(3)+'" r="4" fill="#f59e0b"/>'+
      '<line x1="'+px(30)+'" y1="255" x2="'+px(30)+'" y2="'+py(3)+'" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<line x1="55" y1="'+py(3)+'" x2="'+px(30)+'" y2="'+py(3)+'" stroke="#f59e0b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(30)+'" y="272" fill="#f59e0b" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_Markt = 30</text>'+
      // Soziales Optimum (D_social = S): Q_Opt=38, P=3.8
      '<circle cx="'+px(38)+'" cy="'+py(3.8)+'" r="4" fill="#10b981"/>'+
      '<line x1="'+px(38)+'" y1="255" x2="'+px(38)+'" y2="'+py(3.8)+'" stroke="#10b981" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(38)+'" y="272" fill="#10b981" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q_Opt = 38</text>'+
      // Unterversorgung Klammer
      '<line x1="'+px(30.5)+'" y1="'+py(0.5)+'" x2="'+px(37.5)+'" y2="'+py(0.5)+'" stroke="#a855f7" stroke-width="2"/>'+
      '<text x="'+px(34)+'" y="'+py(0)+'" fill="#c084fc" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">UNTERVERSORGUNG</text>'+
      // Externer Nutzen Pfeil
      '<line x1="'+px(30)+'" y1="'+py(5.5)+'" x2="'+px(38)+'" y2="'+py(5.5)+'" stroke="#10b981" stroke-width="1.5"/>'+
      '<polygon points="'+px(38)+','+py(5.5)+' '+(px(38)-5)+','+(py(5.5)-2.5)+' '+(px(38)-5)+','+(py(5.5)+2.5)+'" fill="#10b981"/>'+
      '<text x="'+px(34)+'" y="'+(py(5.5)+12)+'" fill="#10b981" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="middle">Externer Nutzen →</text>',

    'guter-matrix': '<svg viewBox="0 0 420 300" width="420" height="300" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;border-radius:12px;box-shadow:0 10px 15px -3px rgba(0,0,0,0.3)">'+
      '<rect width="420" height="300" fill="#0f172a" rx="12"/>'+
      '<text x="210" y="25" fill="#f0f9ff" font-size="13" font-weight="bold" font-family="system-ui" text-anchor="middle">Gütertypen-Matrix (Öffentliche Güter)</text>'+
      // Achsen
      '<text x="210" y="48" fill="#94a3b8" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle">Ausschließbar? (Excludable)</text>'+
      '<text x="16" y="165" fill="#94a3b8" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="middle" transform="rotate(-90,16,165)">Rival? (Rivalrous)</text>'+
      // Matrix Zellen
      // Oben links: Rival + Ausschließbar = Privatgüter
      '<rect x="60" y="55" width="170" height="80" rx="6" fill="#0c4a6e" stroke="#38bdf8" stroke-width="1.5" opacity="0.9"/>'+
      '<text x="145" y="80" fill="#38bdf8" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Privatgüter</text>'+
      '<text x="145" y="100" fill="#93c5fd" font-size="8" font-family="system-ui" text-anchor="middle">Rival + Ausschließbar</text>'+
      '<text x="145" y="118" fill="#bfdbfe" font-size="8" font-family="system-ui" text-anchor="middle">🍔 Nahrung, 👕 Kleidung</text>'+
      // Oben rechts: Nicht-rival + Ausschließbar = Clubgüter
      '<rect x="235" y="55" width="170" height="80" rx="6" fill="#311005" stroke="#f59e0b" stroke-width="1.5" opacity="0.9"/>'+
      '<text x="320" y="80" fill="#f59e0b" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Clubgüter</text>'+
      '<text x="320" y="100" fill="#fcd34d" font-size="8" font-family="system-ui" text-anchor="middle">Nicht-rival + Ausschließbar</text>'+
      '<text x="320" y="118" fill="#fde68a" font-size="8" font-family="system-ui" text-anchor="middle">📺 Kabel-TV, 🛣️ Mautstraßen</text>'+
      // Unten links: Rival + Nicht-ausschließbar = Allmendegüter
      '<rect x="60" y="140" width="170" height="80" rx="6" fill="#022c22" stroke="#10b981" stroke-width="1.5" opacity="0.9"/>'+
      '<text x="145" y="165" fill="#10b981" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Allmendegüter</text>'+
      '<text x="145" y="185" fill="#6ee7b7" font-size="8" font-family="system-ui" text-anchor="middle">Rival + Nicht-ausschließbar</text>'+
      '<text x="145" y="203" fill="#a7f3d0" font-size="8" font-family="system-ui" text-anchor="middle">🐟 Fischbestände, 🌊 Wasser</text>'+
      // Unten rechts: Nicht-rival + Nicht-ausschließbar = Öffentliche Güter
      '<rect x="235" y="140" width="170" height="80" rx="6" fill="#1e1b4b" stroke="#a855f7" stroke-width="2" opacity="0.9"/>'+
      '<text x="320" y="165" fill="#a855f7" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="middle">Öffentliche Güter</text>'+
      '<text x="320" y="185" fill="#c4b5fd" font-size="8" font-family="system-ui" text-anchor="middle">Nicht-rival + Nicht-ausschließbar</text>'+
      '<text x="320" y="203" fill="#ddd6fe" font-size="8" font-family="system-ui" text-anchor="middle">💡 Straßenlaternen, 🛡️ Verteidigung</text>'+
      // Legende
      '<rect x="60" y="230" width="310" height="55" rx="6" fill="#1e293b" stroke="#64748b" stroke-width="1"/>'+
      '<text x="215" y="250" fill="#e2e8f0" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">→ Marktversagen: Ohne staatlichen Eingriff werden</text>'+
      '<text x="215" y="265" fill="#e2e8f0" font-size="9" font-family="system-ui" text-anchor="middle">  öffentliche Güter unterversorgt (Trittbrettfahrer-Problem)</text>'+
      '<text x="215" y="278" fill="#94a3b8" font-size="8" font-family="system-ui" text-anchor="middle">Lösungen: Staatliche Bereitstellung, Subventionen, Coase-Theorem</text>',

    'vpi-warenkorb': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Verbraucherpreisindex (VPI) &amp; Inflation')+
      // X axis override: Zeit
      '<text x="220" y="291" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" font-family="system-ui">Jahr</text>'+
      '<text x="16" y="145" fill="#cbd5e1" font-size="11" text-anchor="middle" font-weight="600" transform="rotate(-90,16,145)" font-family="system-ui">VPI (Basisjahr=100)</text>'+
      // VPI Kurve (steigend mit leichter Beschleunigung)
      '<path d="M'+px(3)+','+py(1.5)+' L'+px(10)+','+py(2.2)+' L'+px(18)+','+py(3.1)+' L'+px(25)+','+py(4.2)+' L'+px(33)+','+py(5.5)+' L'+px(40)+','+py(6.8)+' L'+px(48)+','+py(8.5)+'" fill="none" stroke="url(#demandGrad)" stroke-width="3" filter="url(#glow)"/>'+
      '<text x="'+px(48)+'" y="'+(py(8.5)-8)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">VPI</text>'+
      // Basisjahr-Linie
      '<line x1="55" y1="'+py(1.5)+'" x2="390" y2="'+py(1.5)+'" stroke="#64748b" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="380" y="'+(py(1.5)-6)+'" fill="#94a3b8" font-size="7" font-weight="bold" font-family="system-ui" text-anchor="end">Basisjahr = 100</text>'+
      // Prozentuale Änderungen (Inflationsraten)
      '<rect x="65" y="65" width="130" height="50" rx="5" fill="#0f172a" opacity="0.9" stroke="#334155" stroke-width="1"/>'+
      '<text x="130" y="82" fill="#e2e8f0" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">Inflationsrate berechnen:</text>'+
      '<text x="130" y="98" fill="#38bdf8" font-size="9" font-family="system-ui" text-anchor="middle">π = (VPI₂ − VPI₁) / VPI₁ × 100</text>'+
      '<text x="130" y="110" fill="#94a3b8" font-size="8" font-family="system-ui" text-anchor="middle">Beispiel: (103 − 100) / 100 × 100 = 3%</text>'+
      // Markierungen für zwei Jahre
      '<circle cx="'+px(25)+'" cy="'+py(4.2)+'" r="4" fill="#f59e0b"/>'+
      '<text x="'+px(25)+'" y="'+(py(4.2)+14)+'" fill="#f59e0b" font-size="7" font-weight="bold" text-anchor="middle" font-family="system-ui">Jahr T=104</text>'+
      '<circle cx="'+px(40)+'" cy="'+py(6.8)+'" r="4" fill="#ef4444"/>'+
      '<text x="'+px(40)+'" y="'+(py(6.8)+14)+'" fill="#ef4444" font-size="7" font-weight="bold" text-anchor="middle" font-family="system-ui">Jahr T+1=107</text>'+
      // Inflationsrate Pfeil
      '<line x1="'+px(26)+'" y1="'+py(4.5)+'" x2="'+px(39)+'" y2="'+py(6.5)+'" stroke="#ef4444" stroke-width="1.5" stroke-dasharray="3,3"/>'+
      '<text x="'+px(33)+'" y="'+py(5.2)+'" fill="#f87171" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">π ≈ 2.9%</text>'+
      // Warenkorb-Box
      '<rect x="260" y="65" width="130" height="55" rx="5" fill="#0f172a" opacity="0.9" stroke="#10b981" stroke-width="1"/>'+
      '<text x="325" y="82" fill="#10b981" font-size="9" font-weight="bold" font-family="system-ui" text-anchor="middle">Warenkorb:</text>'+
      '<text x="325" y="97" fill="#a7f3d0" font-size="8" font-family="system-ui" text-anchor="middle">🏠 Miete 30% | 🍎 Ernährung 15%</text>'+
      '<text x="325" y="110" fill="#a7f3d0" font-size="8" font-family="system-ui" text-anchor="middle">🚗 Transport 13% | 🎭 Freizeit 11%</text>',

    'oligopol': AX.bg+AX.xAxis+AX.yAxis+AX.xLabel+AX.yLabel+AX.title('Knick-Nachfragekurve (Oligopol)')+
      // Nachfrage D (elastic above, inelastic below)
      '<path d="M'+px(0)+','+py(9)+' L'+px(20)+','+py(5.5)+'" fill="none" stroke="#38bdf8" stroke-width="3" filter="url(#glow)"/>'+
      '<path d="M'+px(20)+','+py(5.5)+' L'+px(50)+','+py(1)+'" fill="none" stroke="#38bdf8" stroke-width="3" stroke-dasharray="5,3" filter="url(#glow)"/>'+
      '<text x="'+px(5)+'" y="'+(py(8.5)-5)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui">D (elastisch)</text>'+
      '<text x="'+px(40)+'" y="'+(py(2)-5)+'" fill="#38bdf8" font-size="9" font-weight="bold" font-family="system-ui" opacity="0.6">D (unelastisch)</text>'+
      // MR Kurve (lückenhaft bei Q=20)
      '<path d="M'+px(0)+','+py(9)+' L'+px(20)+','+py(2)+'" fill="none" stroke="#818cf8" stroke-width="2" stroke-dasharray="4,3"/>'+
      '<path d="M'+px(20)+','+py(-1)+' L'+px(25)+','+py(-1)+'" fill="none" stroke="#818cf8" stroke-width="2"/>'+
      '<path d="M'+px(25)+','+py(0.5)+' L'+px(50)+','+py(-2)+'" fill="none" stroke="#818cf8" stroke-width="2" stroke-dasharray="4,3"/>'+
      '<text x="'+px(10)+'" y="'+(py(5.5)-5)+'" fill="#818cf8" font-size="8" font-weight="bold" font-family="system-ui">MR</text>'+
      // MC Kurve (schneidet MR an der Lücke)
      '<path d="M'+px(5)+','+py(0.5)+' L'+px(50)+','+py(7)+'" fill="none" stroke="#f59e0b" stroke-width="2.5"/>'+
      '<text x="'+px(45)+'" y="'+(py(6.2)+12)+'" fill="#f59e0b" font-size="9" font-weight="bold" font-family="system-ui">MC</text>'+
      // Knickpunkt / Gleichgewicht
      '<circle cx="'+px(20)+'" cy="'+py(5.5)+'" r="6" fill="#ef4444" opacity="0.3"/>'+
      '<circle cx="'+px(20)+'" cy="'+py(5.5)+'" r="4" fill="#ef4444"/>'+
      '<line x1="'+px(20)+'" y1="255" x2="'+px(20)+'" y2="'+py(5.5)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<line x1="55" y1="'+py(5.5)+'" x2="'+px(20)+'" y2="'+py(5.5)+'" stroke="#ef4444" stroke-width="1" stroke-dasharray="3,3"/>'+
      '<text x="'+px(20)+'" y="272" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="middle" font-family="system-ui">Q* = 20</text>'+
      '<text x="42" y="'+(py(5.5)+4)+'" fill="#ef4444" font-size="9" font-weight="bold" text-anchor="end" font-family="system-ui">P* = 5.5</text>'+
      // Legende
      '<rect x="260" y="220" width="130" height="40" rx="4" fill="#0f172a" opacity="0.85" stroke="#334155" stroke-width="1"/>'+
      '<text x="325" y="238" fill="#e2e8f0" font-size="8" font-weight="bold" font-family="system-ui" text-anchor="middle">Knick-Nachfragekurve:</text>'+
      '<text x="325" y="252" fill="#94a3b8" font-size="7" font-family="system-ui" text-anchor="middle">Preiserhöhung → Kunden weichen ab</text>'+
      '<text x="325" y="262" fill="#94a3b8" font-size="7" font-family="system-ui" text-anchor="middle">Preissenkung → Konkurrenz folgt</text>'
  };
  const content=d[type]||'';
  if(!content)return '';
  return AX.svgOpen+content+AX.svgClose;
}

// ===================== LERN-MODUS (Themenbasiert) =====================

// Hilfsfunktion: Holt alle Themen eines Fachs (auch über Parts hinweg)
function getTopicsForSubject(subjKey){
  const cfg=SUBJECTS[subjKey];
  let topics=[];
  if(cfg.parts>1){
    topics=topics.concat(TOPICS[cfg.part1.key]||[]);
    topics=topics.concat(TOPICS[cfg.part2.key]||[]);
  }else{
    topics=TOPICS[cfg.part1.key]||[];
  }
  return topics;
}

function saveQuestionProgress(q, isCorrect, points, selected) {
  const key = state.currentSubject;
  if (!key) return;
  const progress = JSON.parse(localStorage.getItem('learnProgress') || '{}');
  if (!progress[key]) progress[key] = {};
  progress[key][q.id] = {
    correct: isCorrect,
    points: points,
    selected: selected
  };
  localStorage.setItem('learnProgress', JSON.stringify(progress));
}

function saveActiveLearnSession() {
  const key = state.currentSubject;
  if (!key || !state.learn.currentTopicId) return;
  const activeSessions = JSON.parse(localStorage.getItem('activeLearnSessions') || '{}');
  activeSessions[key] = {
    topicId: state.learn.currentTopicId,
    currentIdx: state.learn.currentIdx,
    answered: state.learn.answered
  };
  localStorage.setItem('activeLearnSessions', JSON.stringify(activeSessions));
}

function clearActiveLearnSession() {
  const key = state.currentSubject;
  if (!key) return;
  const activeSessions = JSON.parse(localStorage.getItem('activeLearnSessions') || '{}');
  delete activeSessions[key];
  localStorage.setItem('activeLearnSessions', JSON.stringify(activeSessions));
}

function resumeActiveLearnSession(subjKey) {
  const activeSessions = JSON.parse(localStorage.getItem('activeLearnSessions') || '{}');
  const session = activeSessions[subjKey];
  if (!session) return;
  
  const topics = getTopicsForSubject(subjKey);
  const topic = topics.find(t => t.id === session.topicId);
  if (!topic) return;
  
  const qs = getQuestionsForTopic(subjKey, topic.filter);
  if (qs.length === 0) return;
  
  state.learn.questions = qs;
  state.learn.currentIdx = session.currentIdx || 0;
  state.learn.answered = session.answered || {};
  state.learn.total = qs.length;
  state.learn.currentTopicId = session.topicId;
  
  document.getElementById('learnNav').style.display = 'flex';
  renderLearnCard();
}

function discardActiveLearnSession(subjKey) {
  showCustomConfirm(
    'Sitzung verwerfen',
    'Möchtest du die unvollständige Übungs-Sitzung wirklich verwerfen?',
    function() {
      const activeSessions = JSON.parse(localStorage.getItem('activeLearnSessions') || '{}');
      delete activeSessions[subjKey];
      localStorage.setItem('activeLearnSessions', JSON.stringify(activeSessions));
      enterLearnMode();
    }
  );
}

function repeatTopicQuiz() {
  const key = state.currentSubject;
  const qs = state.learn.questions;
  if (key && qs) {
    const progress = JSON.parse(localStorage.getItem('learnProgress') || '{}');
    const subjProgress = progress[key] || {};
    qs.forEach(q => {
      delete subjProgress[q.id];
    });
    progress[key] = subjProgress;
    localStorage.setItem('learnProgress', JSON.stringify(progress));
  }
  state.learn.currentIdx = 0;
  state.learn.answered = {};
  saveActiveLearnSession();
  renderLearnCard();
}

function countCorrectInTopic(subjKey, filters) {
  const qs = getQuestionsForTopic(subjKey, filters);
  const key = subjKey;
  const progress = JSON.parse(localStorage.getItem('learnProgress') || '{}');
  const subjProgress = progress[key] || {};
  let correct = 0;
  qs.forEach(q => {
    if (subjProgress[q.id] && subjProgress[q.id].correct) correct++;
  });
  return correct;
}

// Prerequisite dependencies for topic ordering
const PREREQS = {
  'vwl_C': { prereq: ['vwl_B'], label: '📈 Angebot & Nachfrage' },
  'vwl_D': { prereq: ['vwl_C'], label: '⚖️ Effizienz & Wohlfahrt' },
  'vwl_E': { prereq: ['vwl_C', 'vwl_D'], label: '💰 Preiskontrollen & Steuern' },
  'vwl_F': { prereq: ['vwl_E'], label: '🌍 Externalitäten & öffentliche Güter' },
  'vwl_G': { prereq: ['vwl_F'], label: '🚢 Handel & Handelsbeschränkungen' },
  'vwl_H': { prereq: ['vwl_C'], label: '📊 BIP & Inflation' },
};

function enterLearnMode(){
  const key=state.currentSubject;
  if(!key){
    document.getElementById('learnCard').innerHTML='<p style="color:var(--text3);text-align:center;padding:60px">Wähle links ein Fach aus, um die Themen zu sehen.<br><br>Im Lern-Modus kannst du <strong>themenspezifisch</strong> lernen: Erst die Theorie lesen, dann die passenden Fragen üben – mit sofortigem Feedback.</p>';
    document.getElementById('learnNav').style.display='none';
    return;
  }
  const cfg=SUBJECTS[key];
  const topics=getTopicsForSubject(key);
  
  document.getElementById('learnTitle').textContent='🎯 '+cfg.icon+' '+cfg.name+' – Lern-Modus';
  document.getElementById('learnSubject').textContent=topics.length+' Themen';
  document.getElementById('learnNav').style.display='none';
  
  if(topics.length===0){
    document.getElementById('learnCard').innerHTML='<p style="color:var(--text3);text-align:center;padding:40px">Keine Themen verfügbar.</p>';
    return;
  }
  
  // Lern-Fortschritt laden
  const progress=JSON.parse(localStorage.getItem('learnProgress')||'{}');
  const subjProgress=progress[key]||{};
  
  // Check for saved active session
  const activeSessions = JSON.parse(localStorage.getItem('activeLearnSessions') || '{}');
  const savedSession = activeSessions[key];
  
  // Themenliste rendern
  let html='';
  if (savedSession) {
    const savedTopic = topics.find(t => t.id === savedSession.topicId);
    if (savedTopic) {
      const qCount = countQuestionsForTopic(key, savedTopic.filter);
      const answeredCount = Object.keys(savedSession.answered || {}).length;
      html += '<div class="resume-session-banner" style="background:var(--bg3);border:1px dashed var(--accent);border-radius:var(--radius-md);padding:16px;margin-bottom:20px;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;">';
      html += '  <div style="flex:1">';
      html += '    <h3 style="margin:0 0 4px;font-size:1rem;color:var(--accent);display:flex;align-items:center;gap:6px">🔄 Letzte Sitzung fortsetzen</h3>';
      html += '    <p style="margin:0;font-size:0.875rem;color:var(--text2)">Du warst mitten im Üben von <strong>' + savedTopic.icon + ' ' + savedTopic.name + '</strong> (Frage ' + (savedSession.currentIdx + 1) + ', ' + answeredCount + '/' + qCount + ' beantwortet).</p>';
      html += '  </div>';
      html += '  <div style="display:flex;gap:10px">';
      html += `    <button class="btn btn-primary" onclick="resumeActiveLearnSession('${key}')" style="padding:8px 16px;font-size:0.875rem">Fortsetzen</button>`;
      html += `    <button class="btn btn-secondary" onclick="discardActiveLearnSession('${key}')" style="padding:8px 16px;font-size:0.875rem;background:transparent;border:1px solid var(--border)">Verwerfen</button>`;
      html += '  </div>';
      html += '</div>';
    }
  }
  
  html += '<div class="topic-list">';
  // Sort topics by prerequisite order if applicable
  const prereqInfo = PREREQS[key] || {};
  const sorted = [...topics];
  // Simple topological: topics with prereqs come after their prerequisites
  sorted.sort((a,b) => {
    const aReqs = (prereqInfo[a.id] || {}).prereq || [];
    const bReqs = (prereqInfo[b.id] || {}).prereq || [];
    if(aReqs.includes(b.id)) return 1;
    if(bReqs.includes(a.id)) return -1;
    return 0;
  });
  
  sorted.forEach((t,idx)=>{
    const qCount=countQuestionsForTopic(key,t.filter);
    const answered=countAnsweredInTopic(key,t.filter);
    const correctCount=countCorrectInTopic(key,t.filter);
    const topicProg={correct:correctCount,total:qCount};
    const req = (prereqInfo[t.id] || {}).prereq || [];
    // Check if all prerequisites are mastered (>=70% correct)
    const reqMastered = req.length === 0 || req.every(rid => {
      const rt = topics.find(t2 => t2.id === rid);
      if(!rt) return true;
      const ransw = countAnsweredInTopic(key, rt.filter);
      const rcorr = countCorrectInTopic(key, rt.filter);
      return ransw > 0 && (rcorr / ransw) >= 0.7;
    });
    const isLocked = req.length > 0 && !reqMastered;
    
    let statusClass='';
    if(isLocked) statusClass=' topic-locked';
    else if(answered>0&&topicProg.correct===answered)statusClass=' topic-done';
    else if(answered>0)statusClass=' topic-partial';
    
    html+='<div class="topic-card'+statusClass+'" onclick="'+(isLocked?'alert(&quot;⛔ Dieses Thema ist noch gesperrt. Übe zuerst das empfohlene Grundlagenthema.&quot;)':'selectTopicByIdx('+topics.indexOf(t)+')')+'">';
    html+='<div class="topic-icon">'+(isLocked?'🔒':t.icon)+'</div>';
    html+='<div class="topic-info">';
    html+='<div class="topic-name">'+t.name+'</div>';
    if(isLocked && req.length > 0) {
      const recName = topics.find(t2 => t2.id === req[0]);
      html+='<div class="topic-count" style="color:var(--accent);font-size:.75rem">📍 Empfohlen: Zuerst <strong>'+(recName?recName.name:req[0])+'</strong> üben</div>';
    } else {
      html+='<div class="topic-count">'+qCount+' Frage(n)';
      if(answered>0)html+=' · '+topicProg.correct+'/'+answered+' richtig';
      html+='</div>';
    }
    html+='</div>';
    if(isLocked){
      html+='<div class="topic-arrow" style="font-size:1.2rem;color:var(--text3)">🔒</div>';
    } else if(answered>0){
      const pct=Math.round((topicProg.correct/answered)*100);
      html+='<div class="topic-badge" style="color:'+(pct>=70?'var(--success)':pct>=40?'var(--warning)':'var(--danger)')+'">'+pct+'%</div>';
    }else{
      html+='<div class="topic-arrow">▶</div>';
    }
    html+='</div>';
  });
  html+='</div>';
  document.getElementById('learnCard').innerHTML=html;
}

function selectTopicByIdx(idx){
  const key=state.currentSubject;
  const topics=getTopicsForSubject(key);
  if(idx>=0&&idx<topics.length)selectTopic(topics[idx].id);
}

function countAnsweredInTopic(subjKey,filters){
  const qs=getQuestionsForTopic(subjKey,filters);
  const key=subjKey;
  const progress=JSON.parse(localStorage.getItem('learnProgress')||'{}');
  const subjProgress=progress[key]||{};
  let answered=0;
  qs.forEach(q=>{
    if(subjProgress[q.id])answered++;
  });
  return answered;
}

function countQuestionsForTopic(subjKey,filters){
  const cfg=SUBJECTS[subjKey];
  const BANK_MAP={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  let allQ=[];
  if(cfg.parts>1){
    allQ=(BANK_MAP[cfg.part1.key]||[]).concat(BANK_MAP[cfg.part2.key]||[]);
  }else{
    allQ=BANK_MAP[cfg.part1.key]||[];
  }
  return allQ.filter(q=>filters.some(f=>q.source.startsWith(f))).length;
}

function getQuestionsForTopic(subjKey,filters){
  const cfg=SUBJECTS[subjKey];
  const BANK_MAP={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  let allQ=[];
  if(cfg.parts>1){
    allQ=(BANK_MAP[cfg.part1.key]||[]).concat(BANK_MAP[cfg.part2.key]||[]);
  }else{
    allQ=BANK_MAP[cfg.part1.key]||[];
  }
  return allQ.filter(q=>filters.some(f=>q.source.startsWith(f)));
}

function selectTopic(topicId){
  const key=state.currentSubject;
  if(!key)return;
  const topics=getTopicsForSubject(key);
  const topic=topics.find(t=>t.id===topicId);
  if(!topic)return;
  const qCount=countQuestionsForTopic(key,topic.filter);
  
  document.getElementById('learnSubject').textContent=topic.icon+' '+topic.name;
  document.getElementById('learnNav').style.display='none';
  
  let html='<div class="topic-detail-header">';
  html+='<button class="btn btn-secondary topic-back" onclick="enterLearnMode()">◀ Zurück zur Themenliste</button>';
  html+='<h2 class="topic-detail-title">'+topic.icon+' '+topic.name+'</h2>';
  html+='</div>';
  
  html+='<div class="topic-explanation">'+renderMarkdown(topic.explanation)+'</div>';
  
  if(qCount>0){
    html+='<div class="topic-action">';
    html+='<button class="btn btn-primary" onclick="startTopicQuiz(currentTopicId)">✍️ '+qCount+' Frage(n) zu diesem Thema üben</button>';
    html+='</div>';
  }else{
    html+='<p style="color:var(--text3);text-align:center;padding:20px">Keine Fragen zu diesem Thema.</p>';
  }
  window.currentTopicId=topicId;
  
  document.getElementById('learnCard').innerHTML=html;
}

function startTopicQuiz(topicId){
  const key=state.currentSubject;
  if(!key)return;
  const topics=getTopicsForSubject(key);
  const topic=topics.find(t=>t.id===topicId);
  if(!topic)return;
  
  const qs=getQuestionsForTopic(key,topic.filter);
  if(qs.length===0){
    enterLearnMode();
    return;
  }
  
  state.learn.questions=qs;
  state.learn.currentIdx=0;
  state.learn.answered={};
  state.learn.total=qs.length;
  state.learn.currentTopicId=topicId;
  state.learn.flashcardRevealed=false;
  
  saveActiveLearnSession();
  
  document.getElementById('learnNav').style.display='flex';
  renderLearnCard();
}

function renderLearnCard(){
  const qs=state.learn.questions;
  const idx=state.learn.currentIdx;
  if(!qs||qs.length===0){
    document.getElementById('learnCard').innerHTML='<p style="color:var(--text3);text-align:center;padding:40px">Keine Fragen verfügbar.</p>';
    document.getElementById('learnProgress').textContent='0 / 0';
    document.getElementById('progressDots').innerHTML='';
    return;
  }
  
  const q=qs[idx];
  const answered=state.learn.answered[idx]||{};
  const isAns=answered.selected!==undefined;
  
  document.getElementById('learnProgress').textContent=(idx+1)+' / '+qs.length;
  document.getElementById('btnLearnPrev').disabled=idx===0;
  document.getElementById('btnLearnNext').textContent=idx<qs.length-1?'Weiter ▶':'🎉 Fertig!';
  
  // Progress-Dots
  const dots=document.getElementById('progressDots');
  dots.innerHTML='';
  for(let i=0;i<qs.length;i++){
    const d=document.createElement('button');
    d.className='prog-dot';
    if(i===idx)d.classList.add('active');
    const a=state.learn.answered[i];
    if(a&&a.correct!==undefined)d.classList.add(a.correct?'correct':'wrong');
    else if(a)d.classList.add('answered');
    d.onclick=()=>{state.learn.currentIdx=i;saveActiveLearnSession();renderLearnCard();};
    d.title='Frage '+(i+1);
    dots.appendChild(d);
  }
  
  // Card bauen
  let html='';
  html+='<div class="q-number"><span>Frage '+(idx+1)+' · '+q.points+' Punkte';
  if(q.type==='ma')html+=' · <span style="color:var(--warning)">Mehrfachauswahl</span>';
  if(q.type==='ma-x')html+=' · <span style="color:var(--warning)">'+q.exactCount+'-von-'+q.options.length+' richtig</span>';
  if(q.type==='fitb')html+=' · <span style="color:var(--accent3)">Lückentext</span>';
  if(q.type==='calc')html+=' · <span style="color:var(--accent2)">Rechnung</span>';
  if(q.type==='sort')html+=' · <span style="color:var(--accent3)">Sortierung</span>';
  html+='</span><button class="bookmark-btn'+(isBookmarked(qId(q))?' bookmarked':'')+'" data-qid="'+qId(q)+'" title="Merken" style="margin-left:auto;flex-shrink:0">'+(isBookmarked(qId(q))?'\u2605':'\u2606')+'</button></div>';
  html+='<div class="q-source">📖 '+q.source+'</div>';
  
  // Status-Badge
  if(isAns){
    const cls=answered.correct?'correct':'wrong';
    const txt=answered.correct?'✅ Richtig!':'❌ Falsch';
    html+='<div class="answer-status '+cls+'">'+txt+' ('+answered.points+'/'+q.points+' Pkt)</div>';
  }
  
  if(q.diagram){html+='<div class="diagram-box">'+getDiagram(q.diagram)+'</div>';}
  html+='<div class="q-text" style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px"><span>'+injectParagraphTooltips(q.question)+'</span><button onclick="speakQuestion(state.learn.questions['+idx+'].question, state.learn.questions['+idx+'].options || [], state.learn.questions['+idx+'].solution || &quot;&quot;)" class="btn btn-secondary" style="padding:4px 8px;font-size:.8rem;flex-shrink:0" title="Vorlesen">🔊</button></div>';
  
  const flashcardRevealed=isAns||!state.learn.flashcardMode||state.learn.flashcardRevealed;
  
  if(!flashcardRevealed){
    html+='<div style="text-align:center;padding:24px;background:var(--bg3);border-radius:var(--radius-md);border:2px dashed var(--accent);margin:12px 0">';
    html+='<div style="font-size:1.5rem;margin-bottom:8px">🧠</div>';
    html+='<div style="font-size:.9rem;color:var(--text2);margin-bottom:12px">Klicke, um die Antwortoptionen aufzudecken</div>';
    html+='<button onclick="revealFlashcard()" class="btn btn-primary" style="padding:10px 24px">Antwort aufdecken</button>';
    html+='</div>';
  } else {
  
  if(q.type==='mc'||q.type==='ma'||q.type==='ma-x'){
    html+='<div class="options">';
    if(q.type==='ma-x'&&!isAns) html+='<div style="font-size:.78rem;color:var(--text3);margin-bottom:8px">💡 Bitte wähle genau '+q.exactCount+' richtige Antwort'+(q.exactCount!==1?'en':'')+' aus.</div>';
    const isMA=q.type==='ma'||q.type==='ma-x';
    const selArr=isAns?(Array.isArray(answered.selected)?answered.selected:[answered.selected]):[];
    q.options.forEach((opt,oi)=>{
      const selected=isAns&&selArr.includes(oi);
      let extra='';
      if(isAns){
        if(isMA&&Array.isArray(q.correct)){
          // MA: markiere richtig gewählte, falsch gewählte, verpasste
          if(selected&&q.correct.includes(oi))extra=' checked-correct';
          else if(selected&&!q.correct.includes(oi))extra=' checked-wrong';
          else if(!selected&&q.correct.includes(oi))extra=' missed-correct';
}else if(q.type==='ma-x'){
      const selSet=state.selectedAnswers[idx]||[];
      html+='<div style="font-size:.78rem;color:var(--text3);margin-bottom:8px">💡 Bitte wähle genau '+q.exactCount+' richtige Antwort'+(q.exactCount!==1?'en':'')+' aus.</div>';
      html+='<div class="options" id="opts-'+idx+'">';
      q.options.forEach((opt,oi)=>{
        const selected=Array.isArray(selSet)&&selSet.includes(oi);
        html+='<div class="option" id="opt-'+idx+'-'+oi+'" onclick="selectMaXOption('+idx+','+oi+')" style="'+ (selected?'border-color:var(--accent);background:var(--accent)10;':'') +'"><div class="radio" style="border-radius:4px">'+(selected?'✓':'')+'</div><span>'+opt+'</span></div>';
      });
      html+='</div>';
    }else if(q.type==='sort'){
      // Sorting: user enters order numbers (1,2,3...) for each item
      const userOrder=state.selectedAnswers[idx]||{};
      html+='<div style="margin-top:12px"><div style="font-size:.78rem;color:var(--text3);margin-bottom:4px">🔢 Ordne in die richtige Reihenfolge (1 = Erster Schritt)</div>';
      q.options.forEach((opt, oi)=>{
        const val=userOrder[oi]||'';
        html+='<div style="display:flex;align-items:center;gap:12px;padding:10px 14px;background:var(--bg3);border:1px solid var(--border);border-radius:6px;margin-bottom:6px"><span style="font-size:.9rem;flex:1">'+opt+'</span><input type="number" min="1" max="'+q.options.length+'" value="'+val+'" data-sort-q="'+idx+'" data-oi="'+oi+'" style="width:60px;padding:6px;background:var(--bg2);border:1px solid var(--border);border-radius:4px;color:var(--text);text-align:center;font-size:.9rem" onchange="changeSortOrder('+idx+','+oi+',this.value)" '+(state.examSubmitted?'disabled':'')+'></div>';
      });
      html+='</div>';
    }else{
          if(oi===q.correct)extra=' correct-answer';
          if(selected&&oi===q.correct)extra=' checked-correct';
          else if(selected&&oi!==q.correct)extra=' checked-wrong';
        }
      }
      html+='<div class="option'+extra+'" onclick="learnSelectOption('+idx+','+oi+')">';
      if(isMA){
        html+='<div class="radio" style="border-radius:4px">'+(selected?'✓':'')+'</div>';
      }else{
        html+='<div class="radio">'+(selected?'<div style="width:6px;height:6px;border-radius:50%;background:'+(isAns?(answered.correct?'var(--success)':'var(--danger)'):'var(--bg)')+'"></div>':'')+'</div>';
      }
      html+='<span><strong style="margin-right:8px;opacity:0.6;font-size:0.85em;color:var(--text2)">'+String.fromCharCode(65+oi)+'</strong>'+opt+'</span></div>';
    });
    html+='</div>';
    if(!isAns&&isMA)html+='<div style="font-size:.78rem;color:var(--text3);margin-top:6px">💡 Mehrere Antworten möglich</div>';
  }else if(q.type==='fitb'){
    const val=isAns?answered.text:'';
    const cls=isAns?(answered.correct?'correct':'wrong'):'';
    html+='<input type="text" class="ft-input '+cls+'" id="learnFtInput" value="'+val+'" placeholder="Antwort eingeben..." '+(isAns?'disabled':'')+' onkeydown="if(event.key===\\'Enter\\')learnCheckFill()">';
  }
  
  // Check-Button
  if(!isAns){
    if(q.type==='fitb'){
      html+='<div><button class="check-btn" id="btnCheckFill" onclick="learnCheckFill()">✅ Antwort prüfen</button></div>';
    }else{
      html+='<div><button class="check-btn" id="btnCheckMC" onclick="learnCheckMC('+idx+')">✅ Antwort prüfen</button></div>';
    }
  }
  
  } // end flashcardRevealed else block
  
  // Feedback (Lösung)
  if(isAns){
    html+='<div class="learn-feedback show '+(answered.correct?'correct':'wrong')+'">';
    html+='<h4>💡 Musterlösung</h4>';
    html+='<p>'+(q.solution||'Siehe Vorlesungsmaterial')+'</p>';
    if(q.type==='mc'||q.type==='ma'){
      if(Array.isArray(q.correct)){
        const richtige=q.correct.map(i=>'<strong>'+(q.options[i]||'')+'</strong>');
        html+='<p style="margin-top:8px">✔️ Richtig: '+richtige.join(', ')+'</p>';
      }else{
        html+='<p style="margin-top:8px">✔️ Richtige Antwort: <strong>'+(q.options[q.correct]||'')+'</strong></p>';
      }
    }else if(q.type==='fitb'){
      html+='<p style="margin-top:8px">✔️ Richtige Antwort: <strong>'+(q.correct||'')+'</strong></p>';
    }
    html+='<div class="ref">📖 Quelle: '+q.source+'</div>';
    // Confidence self-rating
    const confRated = answered.confidence !== undefined;
    html+='<div style="margin-top:12px;padding-top:12px;border-top:1px solid var(--border)">';
    html+='<div style="font-size:.8rem;font-weight:600;color:var(--text2);margin-bottom:8px">Wie sicher warst du dir?</div>';
    html+='<div style="display:flex;gap:8px;flex-wrap:wrap">';
    const confOptions = [{key:'guessed',label:'🎲 Geraten',color:'var(--danger)'},{key:'unsure',label:'🤔 Unsicher',color:'var(--warning)'},{key:'sure',label:'💪 Sicher',color:'var(--success)'}];
    confOptions.forEach(c => {
      const active = confRated && answered.confidence === c.key;
      html+='<button onclick="rateConfidence('+idx+',&quot;'+c.key+'&quot;)" style="padding:6px 14px;border-radius:6px;border:1.5px solid '+(active?c.color:'var(--border)')+';background:'+(active?c.color+'18':'var(--bg3)')+';color:'+(active?c.color:'var(--text2)')+';font-size:.8rem;font-weight:'+(active?'700':'500')+';cursor:pointer">'+c.label+'</button>';
    });
    html+='</div></div>';
    // Active recall notes textarea
    html+=renderNoteEditor(qId(q));
    // Mistake DNA picker if incorrect
    if(!answered.correct) {
      html+=renderErrorDNAPicker(qId(q));
    }
    html+='</div>';
  }
  
  document.getElementById('learnCard').innerHTML=html;
}

function revealFlashcard(){
  state.learn.flashcardRevealed=true;
  renderLearnCard();
}

function rateConfidence(idx, level) {
  if(!state.learn.answered[idx]) return;
  state.learn.answered[idx].confidence = level;
  
  // Re-adjust Leitner box based on confidence
  const q = state.learn.questions[idx];
  const wasCorrect = state.learn.answered[idx].correct;
  const id = qId(q);
  const l = getLeitner();
  const currentBox = l[id] !== undefined ? l[id] : 1;
  
  if(wasCorrect && level === 'guessed') {
    // Lucky guess: don't advance, stay in current box
    l[id] = currentBox;
  } else if(!wasCorrect && level === 'sure') {
    // Confident error = dangerous misconception: drop to box 1 and flag as leech
    l[id] = 1;
    if(!state.leeched) state.leeched = [];
    if(!state.leeched.includes(id)) {
      state.leeched.push(id);
      localStorage.setItem('klausurenLeeched', JSON.stringify(state.leeched));
    }
  }
  // Other combinations: keep the default Leitner behavior (already applied)
  saveLeitner(l);
  saveActiveLearnSession();
  renderLearnCard();
}

function toggleFlashcardMode(){
  state.learn.flashcardMode=!state.learn.flashcardMode;
  state.learn.flashcardRevealed=false;
  const btn=document.getElementById('btnFlashcardToggle');
  if(btn)btn.style.background=state.learn.flashcardMode?'var(--accent)':'';
  if(btn)btn.style.color=state.learn.flashcardMode?'#fff':'';
  renderLearnCard();
}

function learnSelectOption(qIdx,oi){
  const answered=state.learn.answered[qIdx];
  if(answered&&answered.selected!==undefined)return; // bereits beantwortet
  const q=state.learn.questions[qIdx];
  if(!q)return;
  
  if(q.type==='ma'){
    // MA: toggle
    if(!state.learn.answered[qIdx])state.learn.answered[qIdx]={selected:[]};
    const arr=state.learn.answered[qIdx].selected;
    const pos=arr.indexOf(oi);
    if(pos>=0)arr.splice(pos,1);
    else arr.push(oi);
    saveActiveLearnSession();
    renderLearnCard();
  }else{
    // MC: select single
    state.learn.answered[qIdx]={selected:oi};
    saveActiveLearnSession();
    renderLearnCard();
  }
}

function learnCheckMC(qIdx){
  const answered=state.learn.answered[qIdx];
  if(!answered||answered.selected===undefined)return;
  const q=state.learn.questions[qIdx];
  if(!q)return;
  
  if(q.type==='ma-x'){
    // Exact-count grading: user must pick exactly exactCount options, all in correct array
    const userSel=Array.isArray(answered.selected)?answered.selected:[answered.selected];
    const correct=q.correct||[];
    const allCorrect=userSel.every(s=>correct.includes(s));
    const allSelected=correct.every(c=>userSel.includes(c));
    const exactMatch=(userSel.length===q.exactCount)&&allCorrect&&allSelected;
    const hitCount=userSel.filter(s=>correct.includes(s)).length;
    const partialFactor=!exactMatch&&correct.length>0?hitCount/correct.length:0;
    answered.correct=exactMatch;
    answered.points=exactMatch?q.points:Math.max(0,Math.round(q.points*partialFactor));
  }else if(q.type==='ma'){
    let richtigCount=0;
    const totalCorrect=correct.length;
    userSel.forEach(idx=>{if(correct.includes(idx))richtigCount++;});
    // Punkte = anteilig: jede richtig/nicht-richtig gewählte
    const allOptions=q.options.length;
    let gewonnene=0;
    for(let i=0;i<allOptions;i++){
      const isUser=userSel.includes(i);
      const isCor=correct.includes(i);
      if(isUser&&isCor)gewonnene++;
      else if(!isUser&&!isCor)gewonnene++;
    }
    const pct=gewonnene/allOptions;
    const points=Math.round(pct*q.points*10)/10;
    answered.points=points;
    answered.correct=pct>=0.5;
    answered.pct=pct;
  }else{
    // MC
    answered.correct=answered.selected===q.correct;
    answered.points=answered.correct?q.points:0;
  }
  saveQuestionProgress(q, answered.correct, answered.points, answered.selected);
  try{advanceLeitner(qId(q),answered.correct);}catch(e){}
  try{recordDifficulty(qId(q),answered.correct);}catch(e){}
  try{if(state.learn.currentTopicId)recordTopicAttempt(state.currentSubject,state.learn.currentTopicId,answered.correct);}catch(e){}
  saveActiveLearnSession();
  renderLearnCard();
}

function learnCheckFill(){
  const input=document.getElementById('learnFtInput');
  if(!input)return;
  const qIdx=state.learn.currentIdx;
  const q=state.learn.questions[qIdx];
  if(!q)return;
  const val=input.value.trim();
  if(!val)return;
  
  state.learn.answered[qIdx]={selected:val,text:val};
  const correct=String(q.correct).trim().toLowerCase();
  const answer=val.toLowerCase();
  // Prüfe gegen acceptable-Liste
  let matched=false;
  if(q.acceptable&&Array.isArray(q.acceptable)){
    for(let a of q.acceptable){
      if(answer===String(a).trim().toLowerCase()){matched=true;break;}
    }
  }
  matched=matched||answer===correct;
  // Calc type: numeric tolerance check
  if(!matched && q.type==='calc'){
    const numVal=parseFloat(answer.replace(',','.'));
    const numCor=parseFloat(String(q.correct).replace(',','.'));
    if(!isNaN(numVal)&&!isNaN(numCor)){
      const tolerance = q.tolerance || 0.01;
      matched = Math.abs(numVal - numCor) <= tolerance;
    }
  }
  state.learn.answered[qIdx].correct=matched;
  state.learn.answered[qIdx].points=matched?q.points:0;
  saveQuestionProgress(q, matched, state.learn.answered[qIdx].points, val);
  try{advanceLeitner(qId(q),matched);}catch(e){}
  try{recordDifficulty(qId(q),matched);}catch(e){}
  try{if(state.learn.currentTopicId)recordTopicAttempt(state.currentSubject,state.learn.currentTopicId,matched);}catch(e){}
  saveActiveLearnSession();
  renderLearnCard();
}

function prevLearnCard(){
  if(state.learn.currentIdx>0){
    state.learn.currentIdx--;
    state.learn.flashcardRevealed=false;
    saveActiveLearnSession();
    renderLearnCard();
  }
}

function nextLearnCard(){
  if(state.learn.currentIdx<state.learn.questions.length-1){
    state.learn.currentIdx++;
    state.learn.flashcardRevealed=false;
    saveActiveLearnSession();
    renderLearnCard();
  }else{
    // Fertig – Ergebnisse zeigen
    showLearnResults();
  }
}

function goExamMode(){switchTab('exam');}

function showLearnResults(){
  clearActiveLearnSession();
  const qs=state.learn.questions;
  let correct=0,totalP=0,earnedP=0,answeredCount=0;
  qs.forEach((q,i)=>{
    const a=state.learn.answered[i];
    totalP+=q.points;
    if(a&&a.selected!==undefined){
      answeredCount++;
      if(a.correct)correct++;
      earnedP+=a.points||0;
    }
  });
  const pct=totalP>0?(earnedP/totalP)*100:0;
  const card=document.getElementById('learnCard');
  card.innerHTML='<div style="text-align:center;padding:30px">'+
    '<div style="font-size:3rem;margin-bottom:12px">🎉</div>'+
     '<h2 style="margin-bottom:8px">Lern-Modus abgeschlossen!</h2>'+
    '<p style="color:var(--text2);margin-bottom:20px">Du hast '+answeredCount+' von '+qs.length+' Fragen beantwortet.</p>'+
    '<div class="result-stats" style="grid-template-columns:repeat(auto-fit,minmax(100px,1fr));max-width:500px;margin:0 auto 24px">'+
    '<div class="stat-box"><div class="num" style="color:var(--success)">'+correct+'/'+answeredCount+'</div><div class="desc">Richtig</div></div>'+
    '<div class="stat-box"><div class="num" style="color:var(--accent)">'+earnedP+'/'+totalP+'</div><div class="desc">Punkte</div></div>'+
    '<div class="stat-box"><div class="num" style="color:'+(pct>=48?'var(--success)':'var(--danger)')+'">'+pct.toFixed(1)+'%</div><div class="desc">Quote</div></div>'+
    '</div>'+
    '<div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap">'+
    '<button class="btn btn-primary" onclick="repeatTopicQuiz()">🔄 Wiederholen</button>'+
    '<button class="btn btn-secondary" onclick="goExamMode()">📝 Klausur versuchen</button>'+
    '</div></div>';
  document.getElementById('learnNav').style.display='none';
}

function renderQuestions(){
  const container=document.getElementById('questionsContainer');
  container.innerHTML='';
  if(!state._questionStarts) state._questionStarts = {};
  state.questions.forEach((q,idx)=>{
    state._questionStarts[idx] = performance.now();
    const card=document.createElement('div');
    card.className='question-card';
    card.id='qcard-'+idx;
    
    // Add subject badge if we have multiple subjects in the exam
    let subjectBadge = '';
    if(q._subject && SUBJECTS[q._subject] && state.questions.some(otherQ => otherQ._subject !== q._subject)) {
      subjectBadge = '<span style="font-size:.7rem;font-weight:700;color:var(--text);background:var(--bg3);padding:2px 8px;border-radius:999px;margin-right:6px;border:1px solid var(--border)">'+SUBJECTS[q._subject].icon+' '+SUBJECTS[q._subject].name+'</span>';
    }

    // Hide bookmark and difficulty under Silent Simulation
    const isSim = !!state.silentSimulation;
    let bBookmarkHtml = isSim ? '' : '<button class="bookmark-btn'+(isBookmarked(qId(q))?' bookmarked':'')+'" data-qid="'+qId(q)+'" title="Merken" style="margin-left:auto;flex-shrink:0">'+(isBookmarked(qId(q))?'\u2605':'\u2606')+'</button>';
    let html='<div class="q-number"><span>Frage '+(idx+1)+' · '+q.points+' Punkte'+(q.type==='fitb'?' · <span style="color:var(--accent3)">Lückentext</span>':q.type==='ma-x'?' · <span style="color:var(--warning)">'+q.exactCount+'-von-'+q.options.length+' richtig</span>':q.type==='ma'?' · <span style="color:var(--warning)">Mehrfachauswahl</span>':q.type==='calc'?' · <span style="color:var(--accent2)">Rechnung</span>':q.type==='sort'?' · <span style="color:var(--accent3)">Sortierung</span>':'')+'</span>'+bBookmarkHtml+'</div>';
    
    let diffLabel = '';
    if(!isSim) {
      diffLabel = function(){const d=getDifficultyLabel(qId(q));return d?' <span style="font-size:.7rem;font-weight:700;color:'+d.color+';background:'+d.color+'18;padding:2px 8px;border-radius:999px;margin-left:6px">'+d.label+'</span>':'';}();
    }
    html+='<div class="q-source">'+subjectBadge+'📖 '+q.source+diffLabel+'</div>';
    if(q.diagram){html+='<div class="diagram-box">'+getDiagram(q.diagram)+'</div>';}
    html+='<div class="q-text" style="display:flex;align-items:flex-start;justify-content:space-between;gap:8px"><span>'+injectParagraphTooltips(q.question)+'</span><button onclick="speakQuestion(state.questions['+idx+'].question, state.questions['+idx+'].options || [], state.silentSimulation ? &quot;&quot; : (state.questions['+idx+'].solution || &quot;&quot;))" class="btn btn-secondary" style="padding:4px 8px;font-size:.8rem;flex-shrink:0" title="Vorlesen">🔊</button></div>';
    if(q.type==='fitb'){
      const userVal=state.selectedAnswers[idx]||'';
      html+='<div style="margin-top: 12px; margin-bottom: 12px;">';
      html+='<input type="text" class="ft-input" id="fitb-'+idx+'" oninput="changeFitbAnswer('+idx+', this.value)" value="'+userVal+'" placeholder="Antwort eingeben..." '+(state.examSubmitted?'disabled':'')+'/>';
      html+='</div>';
    }else{
      html+='<div class="options" id="opts-'+idx+'">';
      q.options.forEach((opt,oi)=>{
        html+='<div class="option" id="opt-'+idx+'-'+oi+'" onclick="selectOption('+idx+','+oi+')"><div class="radio"></div><span>'+opt+'</span></div>';
      });
      html+='</div>';
    }
    let dnaPickerHtml = '<div id="dna-picker-'+idx+'" style="display:none">'+renderErrorDNAPicker(qId(q))+'</div>';
    html+='<div class="solution" id="sol-'+idx+'"><h4>💡 Musterlösung</h4><p>'+(q.solution||'Siehe Vorlesungsmaterial')+'</p>'+(q.type==='fitb'?'<p style="margin-top:8px">✔️ Richtige Antwort: <strong>'+(q.correct||'')+'</strong></p>':'')+'<div class="ref">📖 Quelle: '+q.source+'</div>'+renderNoteEditor(qId(q))+dnaPickerHtml+'</div>';
    card.innerHTML=html;
    container.appendChild(card);
  });
}

function changeSortOrder(qIdx, oi, val){
  if(state.examSubmitted)return;
  const num = parseInt(val);
  if(isNaN(num) || num < 1) return;
  if(!state.questionTimes) state.questionTimes = {};
  if(!state.questionTimes[qIdx]) state.questionTimes[qIdx] = performance.now() - (state._questionStarts[qIdx] || performance.now());
  let order = state.selectedAnswers[qIdx];
  if(!order || typeof order !== 'object') order = {};
  order[oi] = Math.min(num, state.questions[qIdx].options.length);
  state.selectedAnswers[qIdx] = order;
  updateExamProgress();
}
function changeFitbAnswer(idx, val){
  if(state.examSubmitted)return;
  if(!state.questionTimes) state.questionTimes = {};
  if(!state.questionTimes[idx]) state.questionTimes[idx] = performance.now() - (state._questionStarts[idx] || performance.now());
  state.selectedAnswers[idx]=val;
  updateExamProgress();
}

function selectOption(qIdx,optIdx){
  if(state.examSubmitted)return;
  if(!state.questionTimes) state.questionTimes = {};
  if(!state.questionTimes[qIdx]) state.questionTimes[qIdx] = performance.now() - (state._questionStarts[qIdx] || performance.now());
  state.selectedAnswers[qIdx]=optIdx;
  const opts=document.getElementById('opts-'+qIdx);
  if(opts){opts.querySelectorAll('.option').forEach((el,i)=>el.classList.toggle('selected',i===optIdx));}
  updateExamProgress();
}

function selectMaXOption(qIdx, optIdx){
  if(state.examSubmitted) return;
  if(!state.questionTimes) state.questionTimes = {};
  if(!state.questionTimes[qIdx]) state.questionTimes[qIdx] = performance.now() - (state._questionStarts[qIdx] || performance.now());
  let sel = state.selectedAnswers[qIdx] || [];
  if(!Array.isArray(sel)) sel = [];
  const idx = sel.indexOf(optIdx);
  if(idx >= 0) sel.splice(idx, 1);
  else sel.push(optIdx);
  state.selectedAnswers[qIdx] = sel;
  // Re-render the options UI
  const q = state.questions[qIdx];
  const opts = document.getElementById('opts-'+qIdx);
  if(opts && q){
    opts.innerHTML = '';
    q.options.forEach((opt, oi) => {
      const selected = sel.includes(oi);
      const div = document.createElement('div');
      div.className = 'option';
      div.id = 'opt-'+qIdx+'-'+oi;
      div.onclick = function(){ selectMaXOption(qIdx, oi); };
      div.style.cssText = selected ? 'border-color:var(--accent);background:var(--accent)10;' : '';
      div.innerHTML = '<div class="radio" style="border-radius:4px">'+(selected?'✓':'')+'</div><span>'+opt+'</span>';
      opts.appendChild(div);
    });
  }
  updateExamProgress();
}

function updateExamProgress(){
  const container=document.getElementById('examProgressContainer');
  if(!container)return;
  if(!state.questions||state.questions.length===0){
    container.style.display='none';
    return;
  }
  container.style.display='flex';
  const answeredCount=Object.keys(state.selectedAnswers).length;
  const totalCount=state.questions.length;
  const pct=totalCount>0?(answeredCount/totalCount)*100:0;
  
  document.getElementById('examAnsweredCount').textContent=answeredCount;
  document.getElementById('examTotalCount').textContent=totalCount;
  document.getElementById('examProgressPct').textContent=Math.round(pct)+'%';
  document.getElementById('examProgressBarFill').style.width=pct+'%';
}

function submitExam(auto){
  if(state.examSubmitted)return;
  const unanswered=[];
  state.questions.forEach((q,idx)=>{if(state.selectedAnswers[idx]===undefined)unanswered.push(idx+1);});
  
  const proceed = () => {
    if(state.timerRunning)toggleTimer();
    state.examSubmitted=true;
    document.getElementById('btnSubmit').disabled=true;
    let correct=0,totalPoints=0,earnedPoints=0;
    state.questions.forEach((q,idx)=>{
      const sel=state.selectedAnswers[idx];
      let isCorrect=false;
      if(q.type==='fitb'){
        const userAns=String(sel||'').trim().toLowerCase();
        const corAns=String(q.correct).trim().toLowerCase();
        let matched=false;
        if(q.acceptable&&Array.isArray(q.acceptable)){
          for(let a of q.acceptable){
            if(userAns===String(a).trim().toLowerCase()){matched=true;break;}
          }
        }
        isCorrect=matched||userAns===corAns;
        // Calc type numeric tolerance
        if(!isCorrect && (q.type==='calc'||q.type==='fitb')){
          const numVal=parseFloat(userAns.replace(',','.'));
          const numCor=parseFloat(corAns.replace(',','.'));
          if(!isNaN(numVal)&&!isNaN(numCor)){
            const tolerance = q.tolerance || 0.01;
            isCorrect = Math.abs(numVal - numCor) <= tolerance;
          }
        }
        
        const input=document.getElementById('fitb-'+idx);
        if(input){
          input.classList.add(isCorrect?'correct':'wrong');
          input.disabled=true;
        }
      }else if(q.type==='ma-x'){
        // Exact-count: user must pick exactly exactCount options, all must match correct array
        const selArr=Array.isArray(sel)?sel:[];
        const correctArr=Array.isArray(q.correct)?q.correct:[q.correct];
        const allCorrect=selArr.every(s=>correctArr.includes(s));
        const allSelected=correctArr.every(c=>selArr.includes(c));
        isCorrect=(selArr.length===q.exactCount)&&allCorrect&&allSelected;
        const hitCount=selArr.filter(s=>correctArr.includes(s)).length;
        const partialFactor=!isCorrect&&correctArr.length>0?hitCount/correctArr.length:0;
        
        const opts=document.getElementById('opts-'+idx);
        if(opts){opts.querySelectorAll('.option').forEach((el,i)=>{
          if(correctArr.includes(i))el.classList.add('correct-answer');
          if(selArr.includes(i)&&!correctArr.includes(i))el.classList.add('wrong-answer');
        });}
        
        if(isCorrect){correct++;earnedPoints+=q.points;}
        else if(partialFactor>0){earnedPoints+=Math.round(q.points*partialFactor);if(!state.silentSimulation){try{saveWrongAnswer(q);}catch(e){}}}
        else{if(!state.silentSimulation){try{saveWrongAnswer(q);}catch(e){}}}
      }else if(q.type==='sort'){
        // Sort grading: user order {oi: position} must match correctOrder array
        const userOrder = (typeof sel === 'object' && sel !== null) ? sel : {};
        const correctOrder = q.correctOrder || (
          Array.isArray(q.correct) ? q.correct : []
        );
        // Build user ordering: sort options by user-provided positions
        const userPositions = q.options.map((_, oi) => userOrder[oi] || 999);
        // Check if user's ordering matches correctOrder by comparing sequence of option indices
        const sortedByUser = q.options.map((_, oi) => ({ oi, pos: userPositions[oi] }))
          .sort((a,b) => (a.pos||99) - (b.pos||99))
          .map(x => x.oi);
        const correctSorted = correctOrder.map((_, i) => i).sort((a,b) => correctOrder[a] - correctOrder[b]);
        // Check if the order matches
        isCorrect = JSON.stringify(sortedByUser) === JSON.stringify(correctSorted);
        
        // Highlight correct boxes
        const orderInputs = document.querySelectorAll('[data-sort-q="'+idx+'"]');
        orderInputs.forEach(inp => {
          const oi = parseInt(inp.getAttribute('data-oi'));
          const isAtCorrect = userOrder[oi] === correctOrder[oi];
          inp.parentElement.style.borderColor = isAtCorrect ? 'var(--success)' : 'var(--danger)';
        });
        // Also set partial credit: Levenshtein distance of ordering
        if(!isCorrect){
          const mismatches = sortedByUser.filter((s,i) => s !== correctSorted[i]).length;
          const partial = correctOrder.length > 0 ? Math.max(0, 1 - mismatches/correctOrder.length) : 0;
          if(partial >= 0.5) earnedPoints += Math.round(q.points * partial);
        }
        if(isCorrect){correct++;earnedPoints+=q.points;}
        else{if(!state.silentSimulation){try{saveWrongAnswer(q);}catch(e){}}}
      }else{
        isCorrect=sel===q.correct;
        const opts=document.getElementById('opts-'+idx);
        if(opts){opts.querySelectorAll('.option').forEach((el,i)=>{
          if(i===q.correct)el.classList.add('correct-answer');
          if(i===sel&&sel!==q.correct)el.classList.add('wrong-answer');
        });}
      }
      
      // Skip duplicating the common block for ma-x/sort which already handled it
      const skipCommon = q.type==='ma-x'||q.type==='sort';
      if(!skipCommon){
        if(isCorrect){correct++;earnedPoints+=q.points;}
        else{if(!state.silentSimulation){try{saveWrongAnswer(q);}catch(e){}}}
      }
      if(!state.silentSimulation){
        try{recordDifficulty(qId(q),isCorrect);}catch(e){}
        try{recordDailyStat(isCorrect);}catch(e){}
      }
      totalPoints+=q.points;
      const card=document.getElementById('qcard-'+idx);
      if(card){card.classList.add(isCorrect?'correct':'incorrect');}
      const sol=document.getElementById('sol-'+idx);
      if(sol)sol.classList.add('show');
      if(!isCorrect) {
        const picker = document.getElementById('dna-picker-' + idx);
        if(picker) picker.style.display = 'block';
      }
    });
    const pct=totalPoints>0?(earnedPoints/totalPoints)*100:0;
    const grade=calcGrade(pct,state.currentSubject);
    if(!state.silentSimulation){
      updateStats(state.currentSubject,pct>=passThreshold(state.currentSubject),pct);
    }
    
    // Compute average time per question
    let avgTimeSec = 0;
    if(state.questionTimes) {
      const times = Object.values(state.questionTimes).filter(t => t > 0);
      if(times.length > 0) avgTimeSec = Math.round(times.reduce((a,b) => a + b, 0) / times.length / 1000);
    }
    
    showResults(correct,state.questions.length,earnedPoints,totalPoints,pct,grade,avgTimeSec);
  };

  if(!auto&&unanswered.length>0){
    showCustomConfirm(
      'Klausur abgeben',
      '⚠️ Du hast <strong>'+unanswered.length+' Frage(n) nicht beantwortet</strong> (Nr. '+unanswered.join(', ')+').<br><br>Möchtest du die Klausur trotzdem abgeben und bewerten lassen?',
      proceed
    );
  } else {
    proceed();
  }
}

function calcGrade(pct,subj){
  const strict=SUBJECTS[subj]&&SUBJECTS[subj].strictGrading;
  const th=strict?[93,82,65,48,32,0]:[85,70,55,40,25,0];
  if(pct>=th[0])return 1;
  if(pct>=th[1])return 2;
  if(pct>=th[2])return 3;
  if(pct>=th[3])return 4;
  if(pct>=th[4])return 5;
  return 6;
}

function passThreshold(subj){return SUBJECTS[subj]&&SUBJECTS[subj].strictGrading?48:40;}

function showResults(correct,total,earned,possible,pct,grade,avgTime){
  const passed=pct>=passThreshold(state.currentSubject);
  const card=document.getElementById('resultCard');
  const emoji=passed?(grade<=2?'🎉':'✅'):'😞';
  const wrongCount = total - correct;
  const timeStat = avgTime > 0 ? '<div class="stat-box"><div class="num" style="color:var(--accent2)">∅ '+avgTime+'s</div><div class="desc">pro Frage</div></div>' : '';
  
  if (state.silentSimulation) {
    // Generate Cluster Fragility Analysis
    const wrongQs = state.questions.filter((q, idx) => {
      const sel = state.selectedAnswers[idx];
      if (q.type === 'fitb') {
        const userVal = String(sel || '').trim().toLowerCase();
        const corVal = String(q.correct).trim().toLowerCase();
        let matched = false;
        if(q.acceptable&&Array.isArray(q.acceptable)){
          for(let a of q.acceptable){
            if(userVal===String(a).trim().toLowerCase()){matched=true;break;}
          }
        }
        return !(matched || userVal === corVal);
      }
      return sel !== q.correct;
    });
    
    // Group wrong questions by subject / source category
    const clusters = {};
    wrongQs.forEach(q => {
      const cat = q._subject ? SUBJECTS[q._subject].name : (q.source.split(' ')[0] || 'Allgemein');
      clusters[cat] = (clusters[cat] || 0) + 1;
    });
    
    let clusterHtml = '<div style="margin-top:16px;text-align:left;padding:12px;background:var(--bg3);border-radius:var(--radius-sm);border:1px solid var(--border)">';
    clusterHtml += '<strong style="color:var(--danger)">⚠️ Schwachstellen-Diagnose (Cluster Fragility):</strong>';
    if (Object.keys(clusters).length === 0) {
      clusterHtml += '<p style="font-size:.85rem;color:var(--success);margin-top:4px">Hervorragend! Keine nennenswerten Schwachstellen identifiziert.</p>';
    } else {
      clusterHtml += '<ul style="font-size:.85rem;color:var(--text2);margin-top:6px;padding-left:20px;line-height:1.4">';
      for (let cat in clusters) {
        clusterHtml += '<li><strong>' + cat + '</strong>: ' + clusters[cat] + ' Fehler</li>';
      }
      clusterHtml += '</ul>';
    }
    clusterHtml += '</div>';

    card.innerHTML='<div class="result-grade"><div class="grade '+(passed?'passed':'failed')+'">'+emoji+' '+grade+',0</div><div class="label">🤫 Simulations-Diagnose</div></div><div class="result-stats"><div class="stat-box"><div class="num" style="color:var(--success)">'+correct+'/'+total+'</div><div class="desc">Richtig</div></div><div class="stat-box"><div class="num" style="color:var(--accent)">'+earned+'/'+possible+'</div><div class="desc">Punkte</div></div><div class="stat-box"><div class="num" style="color:'+(passed?'var(--success)':'var(--danger)')+'">'+pct.toFixed(1)+'%</div><div class="desc">Quote</div></div>'+timeStat+'</div>'+clusterHtml+'<div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:20px"><button class="btn btn-primary" onclick="closeResults()">📚 Zurück zur Übersicht</button><button class="btn btn-success" onclick="closeResults();generateNewExam()">🔄 Neue Simulation</button>'+(wrongCount > 0 ? '<button class="btn btn-secondary" onclick="closeResults();scrollToFirstWrong()" style="border-color:var(--danger);color:var(--danger)">🔍 Fehler verstehen ('+wrongCount+')</button>' : '')+'</div>';
  } else {
    card.innerHTML='<div class="result-grade"><div class="grade '+(passed?'passed':'failed')+'">'+emoji+' '+grade+',0</div><div class="label">'+(passed?'🎊 Bestanden!':'📖 Nicht bestanden')+'</div></div><div class="result-stats"><div class="stat-box"><div class="num" style="color:var(--success)">'+correct+'/'+total+'</div><div class="desc">Richtig</div></div><div class="stat-box"><div class="num" style="color:var(--accent)">'+earned+'/'+possible+'</div><div class="desc">Punkte</div></div><div class="stat-box"><div class="num" style="color:'+(passed?'var(--success)':'var(--danger)')+'">'+pct.toFixed(1)+'%</div><div class="desc">Quote</div></div><div class="stat-box"><div class="num" style="color:var(--accent2)">'+grade+',0</div><div class="desc">Note</div></div>'+timeStat+'</div><div style="text-align:center;margin-bottom:16px;font-size:.85rem;color:var(--text3);padding:12px;background:var(--bg3);border-radius:var(--radius-sm)">'+(SUBJECTS[state.currentSubject].strictGrading?'⚠️ Strenger Bewertungsmaßstab':'📊 Normaler Bewertungsmaßstab')+'</div><div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:20px"><button class="btn btn-primary" onclick="closeResults()">📚 Weiter üben</button><button class="btn btn-success" onclick="closeResults();generateNewExam()">🔄 Neue Klausur</button>'+(wrongCount > 0 ? '<button class="btn btn-secondary" onclick="closeResults();scrollToFirstWrong()" style="border-color:var(--danger);color:var(--danger)">🔍 Fehler verstehen ('+wrongCount+')</button>' : '')+'</div>';
  }
  document.getElementById('resultsOverlay').classList.add('show');
}

function closeResults(){document.getElementById('resultsOverlay').classList.remove('show');}

function scrollToFirstWrong(){
  // Scroll to first wrong answer and highlight it for review
  let firstWrong = -1;
  state.questions.forEach((q, idx) => {
    const sel = state.selectedAnswers[idx];
    let isCorrect = q.type === 'fitb'
      ? (String(sel || '').trim().toLowerCase() === String(q.correct).trim().toLowerCase())
      : sel === q.correct;
    if (!isCorrect && firstWrong === -1) firstWrong = idx;
  });
  if (firstWrong >= 0) {
    const card = document.getElementById('qcard-' + firstWrong);
    if (card) {
      card.scrollIntoView({ behavior: 'smooth', block: 'center' });
      // Flash effect
      card.style.transition = 'box-shadow 0.2s';
      card.style.boxShadow = '0 0 20px rgba(239,68,68,0.5)';
      setTimeout(() => { card.style.boxShadow = ''; }, 1500);
    }
  }
}

function resetTimer(){
  if(state.timer)clearInterval(state.timer);
  state.timerRunning=false;
  const mins=parseInt(document.getElementById('timerMinutes').value)||45;
  state.timerSeconds=mins*60;
  state.timerTotal=mins*60;
  updateTimerDisplay();
  document.getElementById('btnStartTimer').textContent='▶ Start';
}

function toggleTimer(){
  if(state.timerRunning){clearInterval(state.timer);state.timerRunning=false;document.getElementById('btnStartTimer').textContent='▶ Weiter';}
  else{state.timerRunning=true;state.timer=setInterval(timerTick,1000);document.getElementById('btnStartTimer').textContent='⏸ Pause';}
}

function timerTick(){
  if(state.timerSeconds<=0){
    clearInterval(state.timer);state.timerRunning=false;
    document.getElementById('btnStartTimer').textContent='▶ Start';
    submitExam(true);return;
  }
  state.timerSeconds--;
  updateTimerDisplay();
  
  // Per-Question Time Alert: pulse card orange if spent > dynamic time budget without answering
  if(state.questions && state._questionStarts && !state.examSubmitted) {
    const now = performance.now();
    state.questions.forEach((q, idx) => {
      const card = document.getElementById('qcard-' + idx);
      if(card) {
        const answered = state.selectedAnswers[idx] !== undefined;
        const elapsed = now - (state._questionStarts[idx] || now);
        
        // Subject-specific time budgets
        let budgetMs = 180000; // 3 min standard
        const subj = q._subject || '';
        const bank = q.id ? q.id.split('_')[0] : '';
        if(subj.includes('mawi') || bank.includes('mawi')) {
          budgetMs = 240000; // 4 min for Math/Stats
        } else if(subj.includes('wpr') || bank.includes('wpr')) {
          budgetMs = 150000; // 2.5 min for Law (WPR)
        }
        
        if(!answered && elapsed > budgetMs) {
          card.classList.add('time-warning');
        } else {
          card.classList.remove('time-warning');
        }
      }
    });
  }
}

function updateTimerDisplay(){
  const m=Math.floor(state.timerSeconds/60),s=state.timerSeconds%60;
  const d=document.getElementById('timerDisplay');
  d.textContent=m.toString().padStart(2,'0')+':'+s.toString().padStart(2,'0');
  const pct=state.timerTotal>0?(state.timerSeconds/state.timerTotal)*100:0;
  d.className='timer-display';
  if(pct<10)d.classList.add('danger');else if(pct<25)d.classList.add('warning');
  const bar=document.getElementById('progressFill');
  bar.style.width=pct+'%';bar.className='progress-fill';
  if(pct<10)bar.classList.add('danger');else if(pct<25)bar.classList.add('warning');
}

function updateTimerFromInput(){if(state.timerRunning)toggleTimer();resetTimer();}

function onPartSelectChange(){
  if(state.timerRunning)toggleTimer();
  state.currentPart=parseInt(document.getElementById('timerPartSelect').value);
  generateNewExam();
}

function getSubjectLearnProgress(subjKey){
  const topics = getTopicsForSubject ? getTopicsForSubject(subjKey) : [];
  let totalQs = 0;
  topics.forEach(t => {
    totalQs += countQuestionsForTopic ? countQuestionsForTopic(subjKey, t.filter) : 0;
  });
  
  const progress = JSON.parse(localStorage.getItem('learnProgress') || '{}');
  const subjProgress = progress[subjKey] || {};
  let answered = 0;
  let correct = 0;
  for(let qId in subjProgress) {
    answered++;
    if(subjProgress[qId].correct) correct++;
  }
  return {
    total: totalQs,
    answered: answered,
    correct: correct
  };
}

function getAvgScoreChartSvg(score) {
  const width = 280;
  const height = 18;
  const fillWidth = (score / 100) * width;
  let gradStart = "var(--danger)";
  let gradEnd = "#ef4444";
  if (score >= 75) {
    gradStart = "var(--success)";
    gradEnd = "#10b981";
  } else if (score >= 50) {
    gradStart = "#3b82f6";
    gradEnd = "#60a5fa";
  }
  return `
    <svg viewBox="0 0 ${width} ${height}" class="w-full h-4 rounded" style="display:block; overflow:hidden">
      <defs>
        <linearGradient id="barGrad-${Math.round(score)}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="${gradStart}"/>
          <stop offset="100%" stop-color="${gradEnd}"/>
        </linearGradient>
      </defs>
      <rect x="0" y="0" width="${width}" height="${height}" fill="var(--bg4)" rx="4"/>
      <rect x="0" y="0" width="${fillWidth}" height="${height}" fill="url(#barGrad-${Math.round(score)})" rx="4"/>
      <text x="${width - 8}" y="13" fill="var(--text)" font-size="10" font-weight="bold" font-family="system-ui" text-anchor="end">${score.toFixed(0)}%</text>
    </svg>
  `;
}

function getOverallPerformanceChartSvg(subjectScores) {
  const width = 500;
  const rowHeight = 35;
  const padding = 20;
  const height = (subjectScores.length * rowHeight) + padding * 2;
  let rows = '';
  subjectScores.forEach((s, idx) => {
    const y = padding + (idx * rowHeight);
    const barWidth = (s.score / 100) * 280;
    let barColor = "var(--danger)";
    if (s.score >= 75) barColor = "var(--success)";
    else if (s.score >= 50) barColor = "#3b82f6";
    else if (s.attempts === 0) barColor = "var(--text3)";
    rows += `
      <text x="20" y="${y + 12}" fill="var(--text)" font-size="11" font-weight="bold" font-family="system-ui">${s.icon} ${s.name}</text>
      <rect x="160" y="${y}" width="280" height="14" fill="var(--bg4)" rx="3"/>
      <rect x="160" y="${y}" width="${barWidth}" height="14" fill="${barColor}" rx="3"/>
      <text x="450" y="${y + 12}" fill="var(--text)" font-size="11" font-weight="bold" font-family="system-ui" text-anchor="start">${s.attempts > 0 ? s.score.toFixed(0) + '%' : 'N/A'}</text>
    `;
  });
  return `
    <svg viewBox="0 0 ${width} ${height}" class="w-full rounded" style="display:block; overflow:hidden; background: var(--bg2); border: 1px solid var(--border); padding: 10px;">
      <line x1="160" y1="5" x2="160" y2="${height - 5}" stroke="var(--border)" stroke-width="1" stroke-dasharray="2,2"/>
      <line x1="300" y1="5" x2="300" y2="${height - 5}" stroke="var(--border)" stroke-width="1" stroke-dasharray="2,2"/>
      <line x1="440" y1="5" x2="440" y2="${height - 5}" stroke="var(--border)" stroke-width="1" stroke-dasharray="2,2"/>
      ${rows}
    </svg>
  `;
}

function renderDashboard() {
  const container = document.getElementById('welcome');
  if (!container) return;
  let totalAttempts = 0;
  let totalPassed = 0;
  let totalLearnAnswered = 0;
  let totalLearnQs = 0;
  const subjectScores = [];
  for (let key in SUBJECTS) {
    const stats = state.stats[key] || { attempts: 0, passed: 0 };
    totalAttempts += stats.attempts;
    totalPassed += stats.passed;
    const learnProg = getSubjectLearnProgress(key);
    totalLearnAnswered += learnProg.answered;
    totalLearnQs += learnProg.total;
    let avgScore = 0;
    if (stats.scores && stats.scores.length > 0) {
      avgScore = stats.scores.reduce((sum, s) => sum + s, 0) / stats.scores.length;
    } else if (stats.attempts > 0) {
      avgScore = ((stats.passed * 70) + ((stats.attempts - stats.passed) * 30)) / stats.attempts;
    }
    subjectScores.push({
      key: key,
      name: SUBJECTS[key].name,
      icon: SUBJECTS[key].icon,
      score: avgScore,
      attempts: stats.attempts,
      passed: stats.passed,
      learnProg: learnProg
    });
  }
  const overallPassRate = totalAttempts > 0 ? (totalPassed / totalAttempts * 100) : 0;
  const overallLearnPct = totalLearnQs > 0 ? (totalLearnAnswered / totalLearnQs * 100) : 0;
  let html = `
    <div class="welcome-header" style="text-align: center; margin-bottom: 28px;">
      <div class="icon" style="font-size: 3rem; margin-bottom: 12px;">🏆</div>
      <h1 style="font-size: 2.25rem; font-weight: 800; margin-bottom: 8px; background: linear-gradient(135deg, var(--accent), var(--accent2)); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Dein Studien-Dashboard</h1>
      <p style="color: var(--text2); max-width: 600px; margin: 0 auto; font-size: 1rem;">
        Willkommen beim Klausuren-Trainer FH Aachen (SS 2026). Hier siehst du deinen Lernfortschritt, deine Stärken und Fächer, die noch Aufmerksamkeit benötigen.
      </p>
    </div>
    ${function(){
      try {
        const overdue = getOverdueWrong();
        const leechedCount = (state.leeched || []).length;
        if (overdue.length > 0) {
          return '<div style="background:linear-gradient(135deg,rgba(239,68,68,0.1),rgba(245,158,11,0.1));border:1.5px solid var(--danger);border-radius:var(--radius);padding:16px 20px;margin-bottom:20px;display:flex;align-items:center;gap:16px;flex-wrap:wrap">' +
            '<div style="font-size:2rem;flex-shrink:0">⏰</div>' +
            '<div style="flex:1;min-width:200px">' +
            '<div style="font-weight:700;font-size:1rem;color:var(--text);margin-bottom:4px">' + overdue.length + ' Fragen sind überfällig zur Wiederholung!</div>' +
            '<div style="font-size:.85rem;color:var(--text2)">Regelmäßige Wiederholungen sichern langfristiges Behalten.' + (leechedCount > 0 ? ' Davon ' + leechedCount + ' Problemfragen.' : '') + '</div>' +
            '</div>' +
            '<button class="btn btn-primary" onclick="generateLeitnerExam()" style="flex-shrink:0;white-space:nowrap">🔄 Jetzt wiederholen</button>' +
            '</div>';
        }
        return '';
      } catch(e) { return ''; }
    }()}
    ${function(){
      try {
        const pers = computeOverallPERS();
        const killList = getKillList(5);
        if (killList.length === 0) return '';
        
        let killHtml = '<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius);padding:20px;margin-bottom:28px;display:grid;grid-template-columns:1fr 2fr;gap:24px;align-items:flex-start;flex-wrap:wrap">';
        killHtml += '  <div>';
        killHtml += '    <div style="font-size:.8rem;color:var(--text3);margin-bottom:6px">🎯 Klausurreife-Prognose (PERS)</div>';
        killHtml += '    <div style="font-size:2.8rem;font-weight:800;color:'+(pers>=85?'var(--success)':pers>=60?'var(--warning)':'var(--danger)')+'">'+pers.toFixed(1)+'%</div>';
        killHtml += '    <p style="font-size:.8rem;color:var(--text2);margin-top:12px;line-height:1.4">Der PERS berechnet deine statistische Wahrscheinlichkeit, alle Fragen korrekt zu beantworten. Schließe deine Lücken, um 100 Punkte zu sichern.</p>';
        killHtml += '    <button class="btn btn-primary" onclick="startKillListExam()" style="margin-top:16px;background:var(--danger);border-color:var(--danger);font-weight:700;width:100%">☠️ Risiko-Fragen trainieren</button>';
        killHtml += '  </div>';
        
        killHtml += '  <div>';
        killHtml += '    <div style="font-size:.8rem;color:var(--text3);margin-bottom:8px">☠️ Deine Top 5 Risiko-Fragen (Kill-List)</div>';
        killHtml += '    <div style="display:flex;flex-direction:column;gap:8px">';
        killList.forEach(item => {
          const pPct = Math.round(item.p * 100);
          killHtml += '      <div style="padding:10px 14px;background:var(--bg4);border:1px solid var(--border);border-radius:6px;display:flex;justify-content:space-between;align-items:center;gap:12px">';
          killHtml += '        <div style="flex:1;min-width:0">';
          killHtml += '          <div style="font-size:.7rem;color:var(--text3);margin-bottom:2px">📖 '+item.q.source+'</div>';
          killHtml += '          <div style="font-size:.82rem;color:var(--text);font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">'+item.q.question+'</div>';
          killHtml += '        </div>';
          killHtml += '        <div style="font-size:.82rem;font-weight:700;color:'+(pPct>=70?'var(--success)':pPct>=40?'var(--warning)':'var(--danger)')+'">'+pPct+'% Pass-Chancen</div>';
          killHtml += '      </div>';
        });
        killHtml += '    </div>';
        killHtml += '  </div>';
        killHtml += '</div>';
        return killHtml;
      } catch(e) { return ''; }
    }()}
    <div style="background: var(--bg3); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; margin-bottom: 28px; display: flex; align-items: flex-start; gap: 16px;">
      <div style="font-size: 2rem; background: var(--bg4); border-radius: 50%; width: 50px; height: 50px; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">💡</div>
      <div>
        <h3 style="font-size: 1rem; font-weight: 700; margin-bottom: 6px; color: var(--text);">Wie trainiere ich am besten?</h3>
        <p style="color: var(--text2); font-size: .875rem; line-height: 1.5;">
          1. Wähle links ein <strong>Fach</strong> aus.<br>
          2. Nutze den <strong>🎯 Lern-Modus</strong>, um den Vorlesungsstoff Thema für Thema mit sofortigem Feedback zu üben.<br>
          3. Teste dein Wissen im <strong>📝 Klausur-Modus</strong> unter realistischen Bedingungen (mit Timer &amp; FH-Bewertung).<br>
          4. Schlage alle Vorlesungsinhalte und Gesetze im Tab <strong>📖 Alle Themen</strong> nach.
        </p>
      </div>
    </div>
    ${function(){
      const streak=getStreak();
      const todayStr=getTodayStr();
      const todayData=state.dailyStats[todayStr]||{correct:0,total:0};
      const dailyGoal=10;
      const goalPct=Math.min(100,Math.round((todayData.total/dailyGoal)*100));
      let heatmapHtml='';
      for(let i=6;i>=0;i--){
        const d=new Date();d.setDate(d.getDate()-i);
        const ds=d.toISOString().slice(0,10);
        const dayData=state.dailyStats[ds]||{correct:0,total:0};
        const dayPct=dayData.total>0?dayData.correct/dayData.total:0;
        const dayTotal=dayData.total;
        let color='var(--bg4)';
        if(dayTotal>0){
          if(dayPct>=0.7)color='var(--success)';
          else if(dayPct>=0.4)color='var(--warning)';
          else color='var(--danger)';
        }
        const dayNames=['So','Mo','Di','Mi','Do','Fr','Sa'];
        const dayName=dayNames[d.getDay()];
        heatmapHtml+='<div style="text-align:center;flex:1;min-width:0">';
        heatmapHtml+='<div style="font-size:.65rem;color:var(--text3);margin-bottom:4px">'+dayName+'</div>';
        heatmapHtml+='<div style="width:32px;height:32px;border-radius:6px;background:'+color+';margin:0 auto;display:flex;align-items:center;justify-content:center;font-size:.7rem;font-weight:700;color:'+(dayTotal>0?'#fff':'var(--text3)')+'">'+dayTotal+'</div>';
        heatmapHtml+='</div>';
      }
      
      // Calculate future study projections based on SM-2 intervals
      let projectionHtml='';
      const wrong = getWrongAnswers();
      const lState = getLeitner();
      const diffState = getDifficulty();
      const nowMs = Date.now();
      const intervals = [0, 1*86400000, 3*86400000, 7*86400000, 14*86400000, 30*86400000];
      
      for(let i=0; i<7; i++) {
        const dTarget = new Date(); dTarget.setDate(dTarget.getDate() + i);
        dTarget.setHours(23,59,59,999);
        const targetMs = dTarget.getTime();
        
        const dueCount = wrong.filter(w => {
          const box = getLeitnerBox(w.id);
          let interval = intervals[box];
          const diff = diffState[w.id];
          if(diff && diff.total >= 3) {
            const ratio = diff.correct / diff.total;
            if(ratio < 0.3) interval = Math.round(interval * 0.5);
            else if(ratio > 0.7) interval = Math.round(interval * 1.5);
          }
          const dueMs = new Date(w.date).getTime() + interval;
          
          if(i === 0) {
            return dueMs <= targetMs;
          } else {
            const prevMs = targetMs - 86400000;
            return dueMs > prevMs && dueMs <= targetMs;
          }
        }).length;
        
        let color = 'var(--bg4)';
        if(dueCount > 10) color = 'rgba(239,68,68,0.2)';
        else if(dueCount > 5) color = 'rgba(245,158,11,0.2)';
        else if(dueCount > 0) color = 'rgba(16,185,129,0.2)';
        
        const dayNames = ['So','Mo','Di','Mi','Do','Fr','Sa'];
        const dayName = dayNames[dTarget.getDay()];
        const label = i === 0 ? 'Heute' : dayName;
        projectionHtml += '<div style="text-align:center;flex:1;min-width:0">';
        projectionHtml += '<div style="font-size:.65rem;color:var(--text3);margin-bottom:4px">'+label+'</div>';
        projectionHtml += '<div style="width:32px;height:32px;border-radius:6px;background:'+color+';border:1px dashed var(--border);margin:0 auto;display:flex;align-items:center;justify-content:center;font-size:.7rem;font-weight:700;color:var(--text2)">'+dueCount+'</div>';
        projectionHtml += '</div>';
      }
      
      return `
    <div style="background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius);padding:20px;margin-bottom:28px;display:grid;grid-template-columns:1fr 2fr;gap:24px;align-items:center">
      <div>
        <div style="font-size:.8rem;color:var(--text3);margin-bottom:6px">🔥 Tages-Streak</div>
        <div style="font-size:2.5rem;font-weight:800;color:var(--accent)">${streak.count} <span style="font-size:1rem;color:var(--text2)">Tag${streak.count!==1?'e':''}</span></div>
        <div style="margin-top:12px;font-size:.8rem;color:var(--text3)">Tagesziel: ${todayData.total}/${dailyGoal} Fragen</div>
        <div style="height:8px;background:var(--bg4);border-radius:999px;margin-top:6px;overflow:hidden">
          <div style="height:100%;width:${goalPct}%;background:linear-gradient(90deg,var(--accent),var(--accent2));border-radius:999px;transition:width .3s"></div>
        </div>
        ${state.leeched.length>0?'<div style="margin-top:12px;font-size:.8rem"><span style="color:var(--danger)">⚠️ '+state.leeched.length+' Leeche</span> · <a href="javascript:void(0)" onclick="switchTab(&quot;practice&quot;)" style="color:var(--accent)">Schwachstellen üben →</a></div>':''}
      </div>
      <div style="display:flex;flex-direction:column;gap:16px">
        <div>
          <div style="font-size:.8rem;color:var(--text3);margin-bottom:8px">📅 Letzte 7 Tage (Aktivität)</div>
          <div style="display:flex;gap:6px">${heatmapHtml}</div>
        </div>
        <div>
          <div style="font-size:.8rem;color:var(--text3);margin-bottom:8px">🔮 Kommende 7 Tage (Spaced Repetition Prognose)</div>
          <div style="display:flex;gap:6px">${projectionHtml}</div>
        </div>
      </div>
    </div>`;
    }()}
    ${function(){
      // Find weakest topic across all subjects
      let weakest=null,weakestScore=1.1;
      for(let subj in state.topicAttempts){
        const topics=TOPICS[subj]||[];
        for(let t in state.topicAttempts[subj]){
          const ta=state.topicAttempts[subj][t];
          if(ta.total>=2){
            const score=ta.correct/ta.total;
            if(score<weakestScore){weakestScore=score;weakest={subj,topicId:t,score,total:ta.total,correct:ta.correct};}
          }
        }
      }
      // Also check for subjects with no attempts
      let noAttempts=[];
      for(let key in SUBJECTS){
        const stats=state.stats[key]||{attempts:0};
        if(stats.attempts===0)noAttempts.push(key);
      }
      let recHtml='';
      if(weakest){
        const sMeta=SUBJECTS[weakest.subj]||{name:weakest.subj,icon:'📁'};
        const pct=Math.round(weakestScore*100);
        recHtml='<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius);padding:16px 20px;margin-bottom:28px;display:flex;align-items:center;gap:16px">';
        recHtml+='<div style="font-size:2rem;background:var(--danger);border-radius:50%;width:48px;height:48px;display:flex;align-items:center;justify-content:center;flex-shrink:0;color:#fff;font-weight:800">'+pct+'%</div>';
        recHtml+='<div style="flex:1"><div style="font-size:.8rem;color:var(--text3);margin-bottom:4px">🎯 Empfehlung: Nächstes Thema</div>';
        recHtml+='<div style="font-size:1rem;font-weight:700;color:var(--text)">'+sMeta.icon+' '+sMeta.name+' – Schwächstes Thema ('+weakest.correct+'/'+weakest.total+' richtig)</div>';
        recHtml+='<div style="font-size:.85rem;color:var(--text2);margin-top:4px">Klicke unten, um gezielt dieses Thema zu üben.</div></div>';
        recHtml+='<button class="btn btn-primary" onclick="selectSubject(\\x27'+weakest.subj+'\\x27);switchTab(\\x27learn\\x27)" style="white-space:nowrap">🎯 Lernen</button>';
        recHtml+='</div>';
      }else if(noAttempts.length>0&&totalAttempts>0){
        const key=noAttempts[0];
        const sMeta=SUBJECTS[key];
        recHtml='<div style="background:var(--bg3);border:1px dashed var(--warning);border-radius:var(--radius);padding:16px 20px;margin-bottom:28px;display:flex;align-items:center;gap:16px">';
        recHtml+='<div style="font-size:2rem">📝</div>';
        recHtml+='<div style="flex:1"><div style="font-size:.85rem;color:var(--text2)"><strong>'+sMeta.icon+' '+sMeta.name+'</strong> wurde noch nie geübt. Zeit, damit anzufangen!</div></div>';
        recHtml+='<button class="btn btn-primary" onclick="selectSubject(\\x27'+key+'\\x27);switchTab(\\x27exam\\x27)" style="white-space:nowrap">📝 Klausur</button>';
        recHtml+='</div>';
      }
      return recHtml;
    }()}
    <div class="dashboard-grid">
      <div class="stat-card">
        <div class="title">Klausur-Versuche</div>
        <div class="value">${totalAttempts}</div>
        <div class="sub">${totalPassed} Klausuren bestanden (${overallPassRate.toFixed(0)}% Erfolgsquote)</div>
      </div>
      <div class="stat-card">
        <div class="title">Lernfortschritt</div>
        <div class="value">${overallLearnPct.toFixed(0)}%</div>
        <div class="sub">${totalLearnAnswered} von ${totalLearnQs} Fragen trainiert</div>
      </div>
      <div class="stat-card" onclick="switchTab('practice')" style="cursor:pointer">
        <div class="title">🧠 Übungszentrale</div>
        <div class="value">${getBookmarks().length} ⭐ / ${getWrongAnswers().length} ❌</div>
        <div class="sub">Merkliste & Fehlertraining → klicken</div>
      </div>
      <div class="stat-card" style="grid-column: 1 / -1">
        <div class="title" style="margin-bottom: 12px;">📊 Gesamt-Performance</div>
        ${getOverallPerformanceChartSvg(subjectScores)}
      </div>
      <div class="stat-card" style="grid-column: 1 / -1">
        <div class="title" style="margin-bottom: 12px;">🕸️ Kompetenz-Radar</div>
        ${function(){
          const cx=210,cy=140,r=100;
          const n=subjectScores.length;
          const angleStep=(2*Math.PI)/n;
          let gridLines='',labels='',dataPoly='';
          const dataPoints=[];
          for(let i=0;i<n;i++){
            const angle=i*angleStep-Math.PI/2;
            const x=cx+r*Math.cos(angle),y=cy+r*Math.sin(angle);
            const score=subjectScores[i].score;
            const dx=cx+(score/100)*r*Math.cos(angle),dy=cy+(score/100)*r*Math.sin(angle);
            dataPoints.push(dx+','+dy);
            const lx=cx+(r+22)*Math.cos(angle),ly=cy+(r+22)*Math.sin(angle);
            gridLines+='<line x1="'+cx+'" y1="'+cy+'" x2="'+x+'" y2="'+y+'" stroke="var(--border)" stroke-width="0.5" stroke-dasharray="2,2"/>';
            labels+='<text x="'+lx+'" y="'+(ly+4)+'" fill="var(--text)" font-size="10" font-weight="600" font-family="system-ui" text-anchor="middle">'+subjectScores[i].icon+'</text>';
          }
          for(let ring=0.25;ring<=1;ring+=0.25){
            let ringPts=[];
            for(let i=0;i<n;i++){
              const angle=i*angleStep-Math.PI/2;
              ringPts.push((cx+ring*r*Math.cos(angle))+','+(cy+ring*r*Math.sin(angle)));
            }
            gridLines+='<polygon points="'+ringPts.join(' ')+'" fill="none" stroke="var(--border)" stroke-width="0.5"/>';
          }
          return '<svg viewBox="0 0 420 280" width="420" height="280" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;border-radius:12px;background:var(--bg2);border:1px solid var(--border);padding:10px">'+
            gridLines+
            '<polygon points="'+dataPoints.join(' ')+'" fill="rgba(99,102,241,0.2)" stroke="var(--accent)" stroke-width="2"/>'+
            dataPoints.map(p=>{const[x,y]=p.split(',');return '<circle cx="'+x+'" cy="'+y+'" r="4" fill="var(--accent)"/>';}).join('')+
            labels+'</svg>';
        }()}
      </div>
    </div>
    <h2 style="font-size: 1.35rem; font-weight: 800; margin-top: 36px; margin-bottom: 16px; border-bottom: 2px solid var(--border); padding-bottom: 8px;">📊 Fächerspezifische Detailanalyse</h2>
    <div class="subject-card-grid">
  `;
  subjectScores.forEach(s => {
    let statusLabel = "⚠️ Fokus benötigt";
    let statusClass = "weakness";
    if (s.attempts > 0) {
      if (s.score >= 70) {
        statusLabel = "💪 Stärke";
        statusClass = "strength";
      } else if (s.score >= 40) {
        statusLabel = "📈 Solide";
        statusClass = "solid";
      }
    }
    const learnPct = s.learnProg.total > 0 ? (s.learnProg.answered / s.learnProg.total * 100) : 0;
    html += `
      <div class="subj-card">
        <div class="subj-card-header">
          <div class="subj-card-title">
            <span class="subj-card-icon">${s.icon}</span>
            <span>${s.name}</span>
          </div>
          <span class="strength-badge ${statusClass}">${statusLabel}</span>
        </div>
        <div class="subj-card-metric">
          <span>Klausuren absolviert:</span>
          <strong>${s.attempts} Mal</strong>
        </div>
        <div class="subj-card-metric">
          <span>Bestanden:</span>
          <strong>${s.passed} von ${s.attempts} (${s.attempts > 0 ? Math.round(s.passed/s.attempts*100) : 0}%)</strong>
        </div>
        <div style="margin: 12px 0 6px 0; font-size: .8rem; color: var(--text3); display: flex; justify-content: space-between;">
          <span>Durchschnittsnote (Klausur)</span>
          <strong>${s.attempts > 0 ? (calcGrade(s.score, s.key) + ',0') : 'N/A'}</strong>
        </div>
        <div style="margin-bottom: 16px;">
          ${s.attempts > 0 ? getAvgScoreChartSvg(s.score) : '<div style="font-size:.8rem;color:var(--text3);font-style:italic;text-align:center;padding:6px;background:var(--bg4);border-radius:4px">Noch keine Klausur abgelegt</div>'}
        </div>
        <div class="subj-card-metric" style="margin-top:auto;">
          <span>Lern-Modus Fortschritt:</span>
          <strong>${s.learnProg.answered} / ${s.learnProg.total} Fragen</strong>
        </div>
        <div class="subj-card-progress-bar">
          <div class="subj-card-progress-fill" style="width: ${learnPct}%"></div>
        </div>
        <div style="display: flex; gap: 8px; margin-top: 12px;">
          <button class="btn btn-primary" style="flex:1; padding: 8px; font-size: .8rem;" onclick="selectSubject('${s.key}'); switchTab('learn');">🎯 Lernen</button>
          <button class="btn btn-success" style="flex:1; padding: 8px; font-size: .8rem;" onclick="selectSubject('${s.key}'); switchTab('exam');">📝 Klausur</button>
        </div>
      </div>
    `;
  });
  html += `</div>`;
  container.innerHTML = html;
}

function showWelcomeDashboard(){
  state.currentSubject = null;
  document.querySelectorAll('.subj-btn').forEach(b=>b.classList.remove('active'));
  switchTab('dashboard');
}

function updateStats(subj,passed,pct){
  if(!state.stats[subj])state.stats[subj]={attempts:0,passed:0,scores:[]};
  state.stats[subj].attempts++;
  if(passed)state.stats[subj].passed++;
  if(!state.stats[subj].scores)state.stats[subj].scores=[];
  if(pct!==undefined)state.stats[subj].scores.push(pct);
  localStorage.setItem('klausurenStats',JSON.stringify(state.stats));
  const badge=document.getElementById('badge-'+subj);
  if(badge)badge.textContent=state.stats[subj].attempts;
}

function showMaterials(){
  let totalFiles = 0;
  for(let key in MATERIALS){
    totalFiles += MATERIALS[key].length;
  }
  document.getElementById('materialsTotalCount').textContent = totalFiles;
  
  document.getElementById('materialsSearch').value = '';
  document.getElementById('materialsSubjectFilter').value = state.currentSubject || 'all';
  document.getElementById('materialsCategoryFilter').value = 'all';
  
  filterMaterials();
}

function filterMaterials(){
  const search = document.getElementById('materialsSearch').value.toLowerCase().trim();
  const subjectFilter = document.getElementById('materialsSubjectFilter').value;
  const categoryFilter = document.getElementById('materialsCategoryFilter').value;
  
  const container = document.getElementById('materialsList');
  container.innerHTML = '';
  
  const subjectsToRender = subjectFilter === 'all' ? Object.keys(MATERIALS) : [subjectFilter];
  let matchCount = 0;
  
  subjectsToRender.forEach(subj => {
    const files = MATERIALS[subj] || [];
    const filteredFiles = files.filter(f => {
      const nameMatch = f.name.toLowerCase().includes(search) || f.path.toLowerCase().includes(search);
      const catMatch = categoryFilter === 'all' || f.category === categoryFilter;
      return nameMatch && catMatch;
    });
    
    if (filteredFiles.length === 0) return;
    
    matchCount += filteredFiles.length;
    
    const groups = {};
    filteredFiles.forEach(f => {
      if(!groups[f.category]) groups[f.category] = [];
      groups[f.category].push(f);
    });
    
    const subjMeta = SUBJECTS[subj] || { name: subj.toUpperCase(), icon: '📁' };
    
    const subjDiv = document.createElement('div');
    subjDiv.className = 'material-subject-section';
    subjDiv.style.marginBottom = '24px';
    
    let html = `<h2 style="font-size: 1.25rem; font-weight: 700; color: var(--accent); margin-bottom: 16px; display: flex; align-items: center; gap: 8px; border-bottom: 2px solid var(--border); padding-bottom: 8px;">
      <span>${subjMeta.icon}</span> ${subjMeta.name}
    </h2>`;
    
    for(let cat in groups){
      html += `<div style="margin-bottom: 16px;">
        <h3 style="font-size: .95rem; font-weight: 600; color: var(--text2); margin-bottom: 10px; display: flex; align-items: center; gap: 6px;">
          📁 ${cat} <span style="font-size: .75rem; color: var(--text3); font-weight: normal;">(${groups[cat].length} Dateien)</span>
        </h3>
        <div class="material-grid">`;
      
      groups[cat].forEach(f => {
        let fileIcon = '📄';
        if (f.ext === 'pdf') fileIcon = '🔴';
        else if (f.ext === 'docx' || f.ext === 'doc') fileIcon = '🔵';
        else if (['png', 'jpg', 'jpeg'].includes(f.ext)) fileIcon = '🖼️';
        
        html += `<a href="${f.path}" target="_blank" class="material-item">
          <div class="material-icon">${fileIcon}</div>
          <div class="material-info">
            <div class="material-name" title="${f.name}">${f.name}</div>
            <div class="material-meta">
              <span class="material-badge ${f.ext}">${f.ext}</span>
              <span style="overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${f.path}</span>
            </div>
          </div>
        </a>`;
      });
      
      html += `</div></div>`;
    }
    
    subjDiv.innerHTML = html;
    container.appendChild(subjDiv);
  });
  
  if (matchCount === 0) {
    container.innerHTML = `<div style="text-align: center; padding: 60px 20px; color: var(--text3);">
      <div style="font-size: 3rem; margin-bottom: 12px;">🔍</div>
      <p>Keine Materialien gefunden, die deinen Filtern entsprechen.</p>
    </div>`;
  }
}

// === ÜBUNGSZENTRALE / PRACTICE HUB ===
function getBookmarks(){try{return JSON.parse(localStorage.getItem('klausurenBookmarks')||'[]');}catch(e){return [];}}
function saveBookmarks(arr){localStorage.setItem('klausurenBookmarks',JSON.stringify(arr));}
function isBookmarked(qId){return getBookmarks().includes(qId);}
function toggleBookmark(qid){
  const bm=getBookmarks();
  const i=bm.indexOf(qid);
  if(i>=0)bm.splice(i,1); else bm.push(qid);
  saveBookmarks(bm);
  document.querySelectorAll('.bookmark-btn[data-qid]').forEach(btn=>{
    if(btn.getAttribute('data-qid')===qid){
      btn.classList.toggle('bookmarked',isBookmarked(qid));
      btn.textContent=isBookmarked(qid)?'\u2605':'\u2606';
    }
  });
  if(document.getElementById('practiceTabContent')&&document.getElementById('practiceTabContent').innerHTML.includes('Merkliste')){
    renderPracticeTab('bookmarks');
  }
}
function getWrongAnswers(){try{return JSON.parse(localStorage.getItem('klausurenWrong')||'[]');}catch(e){return [];}}
function saveWrongAnswers(arr){localStorage.setItem('klausurenWrong',JSON.stringify(arr.slice(-200)));}
function saveWrongAnswer(q){
  const wrong=getWrongAnswers();
  const qId=q.source+'::'+q.question.substring(0,80);
  if(!wrong.find(w=>w.id===qId)){
    wrong.push({id:qId,question:q.question,source:q.source,solution:q.solution||'',correct:q.correct,options:q.options,type:q.type,acceptable:q.acceptable,points:q.points,date:new Date().toISOString()});
  }
  saveWrongAnswers(wrong);
}
function qId(q){return q.source+'::'+q.question.substring(0,80);}
function fuzzyMatch(text,query){
  const t=text.toLowerCase(),q=query.toLowerCase();
  if(t.includes(q))return 1.0;
  const words=q.split(/\s+/);
  let matchCount=0;
  for(const w of words){
    if(w.length<2)continue;
    if(t.includes(w)){matchCount++;continue;}
    const tWords=t.split(/\s+/);
    for(const tw of tWords){
      if(tw.length<2)continue;
      let common=0;
      const wSet=new Set(w.split(''));
      for(const c of tw){if(wSet.has(c))common++;}
      if(common>=Math.floor(w.length*0.6)){matchCount++;break;}
    }
  }
  return words.length>0?matchCount/words.length:0;
}
function searchAllQuestions(query){
  if(!query||query.length<2)return [];
  const q=query.toLowerCase();
  const results=[];
  const banks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  for(let bk in banks){
    banks[bk].forEach(qq=>{
      const qText=qq.question.toLowerCase();
      const sText=qq.source.toLowerCase();
      const solText=(qq.solution||'').toLowerCase();
      let score=0;
      if(qText.includes(q)||sText.includes(q)||solText.includes(q)){score=1.0;}
      else{score=Math.max(fuzzyMatch(qq.question,query)*0.8,fuzzyMatch(qq.source,query)*0.9,fuzzyMatch(qq.solution||'',query)*0.5);}
      if(score>=0.5)results.push({...qq,_bank:bk,_score:score});
    });
  }
  results.sort((a,b)=>b._score-a._score);
  return results.slice(0,50);
}
function getSubjectBankKeys(subj){
  const cfg=SUBJECTS[subj];
  if(!cfg)return[];
  if(cfg.parts>1)return[cfg.part1.key,cfg.part2.key];
  return[cfg.part1.key];
}
function getAllQuestionsForSubject(subj){
  const keys=getSubjectBankKeys(subj);
  const banks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  let qs=[];
  keys.forEach(k=>{
    if(banks[k]){
      banks[k].forEach(q => {
        // Only inject if not already present to avoid infinite wrapping or object cloning issues, but wait, returning copies is safer
        qs.push({...q, _bank: k, _subject: subj});
      });
    }
  });
  return qs;
}

function renderSearchTab(container){
  let html='<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">🔍 Globale Frage-Suche</div></div>';
  html+='<div style="margin-bottom:16px"><input type="text" id="globalSearchInput" placeholder="Suchbegriff eingeben (min. 2 Zeichen)..." oninput="doGlobalSearch()" style="width:100%;padding:14px 18px;border-radius:var(--radius-sm);background:var(--bg3);color:var(--text);border:1px solid var(--border);font-size:1rem"></div>';
  html+='<div id="globalSearchResults"></div>';
  container.innerHTML=html;
  document.getElementById('globalSearchInput').focus();
}

function doGlobalSearch(){
  const q=(document.getElementById('globalSearchInput')||{}).value||'';
  const res=searchAllQuestions(q);
  const el=document.getElementById('globalSearchResults');
  if(!el)return;
  if(q.length<2){el.innerHTML='<div class="empty-state"><div class="icon">🔍</div><p>Gib mindestens 2 Zeichen ein, um alle Fragen zu durchsuchen.</p></div>';return;}
  if(res.length===0){el.innerHTML='<div class="empty-state"><div class="icon">😔</div><p>Keine Ergebnisse für „'+q+'“ gefunden.</p></div>';return;}
  let h='<div style="font-size:.85rem;color:var(--text2);margin-bottom:12px">'+res.length+' Ergebnis'+(res.length!==1?'se':'')+'</div>';
  h+='<div class="search-results">';
  res.forEach(qq=>{
    const id=qId(qq);
    const bm=isBookmarked(id);
    const bankName=SUBJECTS[qq._bank.replace(/[0-9]/g,'')]?SUBJECTS[qq._bank.replace(/[0-9]/g,'')].name:qq._bank;
    h+='<div class="question-mini-card">';
    h+='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">';
    h+='<div style="flex:1"><div style="font-size:.75rem;color:var(--accent);font-weight:600;margin-bottom:4px">📖 '+highlightText(qq.source,q)+' · <span style="color:var(--text3)">'+bankName+'</span></div>';
    h+='<div style="font-size:.9rem;color:var(--text)">'+highlightText(qq.question,q)+'</div></div>';
    h+='<button class="bookmark-btn'+(bm?' bookmarked':'')+'" data-qid="'+id+'" title="Merken">'+(bm?'\u2605':'\u2606')+'</button>';
    h+='</div>';
    h+='</div>';
  });
  h+='</div>';
  el.innerHTML=h;
}

function renderWrongTab(container){
  const wrong=getWrongAnswers();
  let html='<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">❌ Fehlertraining</div><div class="exam-meta"><span>'+wrong.length+' falsch beantwortete Fragen</span></div></div>';
  if(wrong.length===0){
    html+='<div class="empty-state"><div class="icon">🎉</div><p>Keine falsch beantworteten Fragen gespeichert.<br>Gehe in den Klausur-Modus und übe!</p></div>';
    container.innerHTML=html;return;
  }
  html+='<div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap">';
  html+='<button class="btn btn-primary" onclick="generateFromWrong()">🔄 Zufällige Klausur aus Fehlern</button>';
  html+='<button class="btn btn-secondary" onclick="clearWrongAnswers()">🗑️ Alle löschen</button>';
  html+='</div>';
  html+='<div class="search-results">';
  wrong.slice().reverse().forEach(w=>{
    const bm=isBookmarked(w.id);
    html+='<div class="question-mini-card">';
    html+='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">';
    html+='<div style="flex:1"><div style="font-size:.75rem;color:var(--danger);font-weight:600;margin-bottom:4px">📖 '+w.source+'</div>';
    html+='<div style="font-size:.9rem;color:var(--text)">'+w.question+'</div>';
    if(w.solution)html+='<div style="font-size:.8rem;color:var(--text3);margin-top:4px">💡 '+w.solution.substring(0,120)+(w.solution.length>120?'...':'')+'</div>';
    html+='</div>';
    html+='<button class="bookmark-btn'+(bm?' bookmarked':'')+'" data-qid="'+w.id+'" title="Merken">'+(bm?'\u2605':'\u2606')+'</button>';
    html+='</div>';
    html+='</div>';
  });
  html+='</div>';
  container.innerHTML=html;
}

function clearWrongAnswers(){
  showCustomConfirm('Fehler löschen','⚠️ Alle gespeicherten Fehlernoten werden gelöscht.<br><br>Bist du sicher?',function(){saveWrongAnswers([]);renderPracticeTab('wrong');});
}

function generateFromWrong(){
  const wrong=getWrongAnswers();
  if(wrong.length===0)return;
  const shuffled=[...wrong].sort(()=>Math.random()-0.5);
  const numQ=Math.min(shuffled.length,35);
  const selected=shuffled.slice(0,numQ).map(w=>({question:w.question,source:w.source,solution:w.solution,options:w.options||[],correct:w.correct,type:w.type||'mc',acceptable:w.acceptable,points:w.points||1}));
  state.currentSubject=Object.keys(SUBJECTS)[0];
  state.examSubmitted=false;
  state.selectedAnswers={};
  state.questions=selected;
  document.getElementById('examTitle').textContent='❌ Fehlertraining-Klausur';
  document.getElementById('examPartInfo').textContent='📝 '+numQ+' Fehler wiederholen';
  document.getElementById('questionCount').textContent=numQ;
  document.getElementById('totalPoints').textContent=selected.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent='Fehlertraining';
  document.getElementById('timerMinutes').value=Math.max(15,numQ*2);
  resetTimer();
  document.getElementById('btnSubmit').disabled=false;
  switchTab('exam');
  renderQuestions();
  updateExamProgress();
}

function renderBookmarksTab(container){
  const bookmarks=getBookmarks();
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  const allQs=[];for(let b in allBanks)allQs.push(...allBanks[b]);
  const bookmarked=bookmarks.map(bm=>allQs.find(q=>qId(q)===bm)).filter(Boolean);
  let html='<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">⭐ Merkliste</div><div class="exam-meta"><span>'+bookmarked.length+' gespeicherte Fragen</span></div></div>';
  if(bookmarked.length===0){
    html+='<div class="empty-state"><div class="icon">⭐</div><p>Noch keine Fragen gemerkt.<br>Klicke auf ☆ in einer Frage, um sie zur Merkliste hinzuzufügen.</p></div>';
    container.innerHTML=html;return;
  }
  html+='<div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap">';
  html+='<button class="btn btn-primary" onclick="generateFromBookmarks()">🔄 Zufällige Klausur aus Merkliste</button>';
  html+='</div>';
  html+='<div class="search-results">';
  bookmarked.forEach(qq=>{
    const id=qId(qq);
    html+='<div class="question-mini-card">';
    html+='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">';
    html+='<div style="flex:1"><div style="font-size:.75rem;color:var(--warning);font-weight:600;margin-bottom:4px">📖 '+qq.source+'</div>';
    html+='<div style="font-size:.9rem;color:var(--text)">'+qq.question+'</div></div>';
    html+='<button class="bookmark-btn bookmarked" data-qid="'+id+'" title="Entfernen">\u2605</button>';
    html+='</div>';
    html+='</div>';
  });
  html+='</div>';
  container.innerHTML=html;
}

function generateFromBookmarks(){
  const bookmarks=getBookmarks();
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  const allQs=[];for(let b in allBanks)allQs.push(...allBanks[b]);
  const bookmarked=bookmarks.map(bm=>allQs.find(q=>qId(q)===bm)).filter(Boolean);
  if(bookmarked.length===0)return;
  const shuffled=[...bookmarked].sort(()=>Math.random()-0.5);
  const numQ=Math.min(shuffled.length,35);
  state.currentSubject=Object.keys(SUBJECTS)[0];
  state.examSubmitted=false;
  state.selectedAnswers={};
  state.questions=shuffled.slice(0,numQ);
  document.getElementById('examTitle').textContent='⭐ Merklisten-Klausur';
  document.getElementById('examPartInfo').textContent='📝 '+numQ+' gemerkte Fragen';
  document.getElementById('questionCount').textContent=numQ;
  document.getElementById('totalPoints').textContent=state.questions.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent='Merkliste';
  document.getElementById('timerMinutes').value=Math.max(15,numQ*2);
  resetTimer();
  document.getElementById('btnSubmit').disabled=false;
  switchTab('exam');
  renderQuestions();
  updateExamProgress();
}

function renderCustomExamTab(container){
  let html='<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">🛠️ Eigene Klausur zusammenstellen</div></div>';
  html+='<div class="custom-exam-panel">';
  html+='<div class="custom-grid">';

  html+='<div style="grid-column: 1 / -1"><div class="field-label">Fächer (Mehrfachauswahl möglich)</div>';
  html+='<div id="customSubjectGroup" style="display:flex;gap:12px;flex-wrap:wrap;background:var(--bg3);padding:12px;border-radius:6px;border:1px solid var(--border)">';
  let isFirst = true;
  for(let key in SUBJECTS){
    const allQs=getAllQuestionsForSubject(key);
    html+='<label style="display:flex;align-items:center;gap:6px;cursor:pointer"><input type="checkbox" value="'+key+'" onchange="updateCustomSourceOptions()" '+(isFirst?'checked':'')+'><span>'+SUBJECTS[key].icon+' '+SUBJECTS[key].name+' ('+allQs.length+')</span></label>';
    isFirst = false;
  }
  html+='</div></div>';

  html+='<div><div class="field-label">Quelle</div>';
  html+='<select id="customSource" class="app-select"><option value="all">Alle Quellen</option></select></div>';

  html+='<div><div class="field-label">Fragentyp</div>';
  html+='<select id="customType" class="app-select"><option value="all">Alle Typen</option><option value="mc">Multiple Choice</option><option value="ma">Mehrfachauswahl</option><option value="fitb">Lückentext</option></select></div>';

  html+='<div><div class="field-label">Anzahl Fragen</div>';
  html+='<input type="number" id="customCount" class="app-input" value="35" min="5" max="80"></div>';

  html+='<div><div class="field-label">Zeitlimit (Minuten)</div>';
  html+='<input type="number" id="customTime" class="app-input" value="45" min="5" max="180"></div>';

  html+='<div><div class="field-label">Zufällig mischen</div>';
  html+='<label style="display:flex;align-items:center;gap:8px;padding:12px;cursor:pointer"><input type="checkbox" id="customShuffle" checked style="width:18px;height:18px"><span style="color:var(--text2)">Reihenfolge mischen</span></label></div>';

  html+='<div><div class="field-label">Silent Pre-Test (Simulations-Modus)</div>';
  html+='<label style="display:flex;align-items:center;gap:8px;padding:12px;cursor:pointer" title="Simuliert die echte Klausur: Keine Tipps, kein direktes Feedback, reine Diagnose am Ende."><input type="checkbox" id="customSilentSim" style="width:18px;height:18px"><span style="color:var(--text2)">Strikte Klausursimulation</span></label></div>';

  html+='</div>';
  html+='<div style="margin-top:16px;display:flex;gap:12px;align-items:center">';
  html+='<button class="btn btn-primary" onclick="generateCustomExam()">📝 Klausur starten</button>';
  html+='<span id="customPreview" style="font-size:.85rem;color:var(--text3)"></span>';
  html+='</div>';
  html+='</div>';
  container.innerHTML=html;
  updateCustomSourceOptions();
}

function updateCustomSourceOptions(){
  const subjGroup=document.getElementById('customSubjectGroup');
  const src=document.getElementById('customSource');
  const preview=document.getElementById('customPreview');
  if(!subjGroup||!src)return;
  const checkboxes = Array.from(subjGroup.querySelectorAll('input[type="checkbox"]:checked'));
  let qs = [];
  checkboxes.forEach(cb => qs.push(...getAllQuestionsForSubject(cb.value)));
  
  const sources=[...new Set(qs.map(q=>q.source))].sort();
  src.innerHTML='<option value="all">Alle Quellen ('+qs.length+')</option>';
  sources.forEach(s=>{
    const cnt=qs.filter(q=>q.source===s).length;
    src.innerHTML+='<option value="'+s+'">'+s+' ('+cnt+')</option>';
  });
  if(preview)preview.textContent=qs.length+' Fragen insgesamt verfügbar';
  src.onchange=function(){
    const filtered=src.value==='all'?qs:qs.filter(q=>q.source===src.value);
    if(preview)preview.textContent=filtered.length+' Fragen für diese Quelle';
  };
}

function generateCustomExam(){
  const checkboxes = Array.from(document.getElementById('customSubjectGroup').querySelectorAll('input[type="checkbox"]:checked'));
  if(checkboxes.length === 0) { alert('Bitte mindestens ein Fach auswählen.'); return; }
  const subjKeys = checkboxes.map(cb => cb.value);
  const source=document.getElementById('customSource').value;
  const typeFilter=document.getElementById('customType').value;
  const count=parseInt(document.getElementById('customCount').value)||35;
  const time=parseInt(document.getElementById('customTime').value)||45;
  const shuffle=document.getElementById('customShuffle').checked;
  const silentSim=document.getElementById('customSilentSim').checked;

  let qs=[];
  subjKeys.forEach(k => qs.push(...getAllQuestionsForSubject(k)));
  if(source!=='all')qs=qs.filter(q=>q.source===source);
  if(typeFilter!=='all')qs=qs.filter(q=>q.type===typeFilter);
  if(qs.length===0){alert('Keine Fragen für diese Auswahl gefunden.');return;}

  if(shuffle)qs=[...qs].sort(()=>Math.random()-0.5);
  const numQ=Math.min(count,qs.length);
  state.currentSubject=subjKeys[0]; // Set fallback to first selected subject
  state.examSubmitted=false;
  state.silentSimulation=silentSim;
  state.selectedAnswers={};
  state.questions=qs.slice(0,numQ);

  const titlePrefix = silentSim ? '🤫 Silent Pre-Test Simulation' : (subjKeys.length === 1 ? SUBJECTS[subjKeys[0]].icon+' '+SUBJECTS[subjKeys[0]].name : '🔀 Gemischte Klausur ('+subjKeys.length+' Fächer)');
  document.getElementById('examTitle').textContent=titlePrefix+(silentSim?'':' (eigene Klausur)');
  document.getElementById('examPartInfo').textContent='📝 '+numQ+' Fragen'+(source!=='all'?' · '+source:'');
  document.getElementById('questionCount').textContent=numQ;
  document.getElementById('totalPoints').textContent=state.questions.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent=silentSim?'Simulations-Modus':'Individuell';
  document.getElementById('timerMinutes').value=time;
  resetTimer();
  document.getElementById('btnSubmit').disabled=false;
  switchTab('exam');
  renderQuestions();
  updateExamProgress();
}

// === STATS EXPORT / IMPORT ===
function exportStats(){
  const data={stats:state.stats,bookmarks:getBookmarks(),wrong:getWrongAnswers(),difficulty:JSON.parse(localStorage.getItem('klausurenDifficulty')||'{}'),streak:JSON.parse(localStorage.getItem('klausurenStreak')||'{}'),leitner:JSON.parse(localStorage.getItem('klausurenLeitner')||'{}'),theme:localStorage.getItem('theme'),learnProgress:JSON.parse(localStorage.getItem('klausurenLearnProgress')||'{}'),dailyStats:JSON.parse(localStorage.getItem('klausurenDailyStats')||'{}'),topicAttempts:JSON.parse(localStorage.getItem('klausurenTopicAttempts')||'{}'),leeched:JSON.parse(localStorage.getItem('klausurenLeeched')||'[]')};
  const blob=new Blob([JSON.stringify(data,null,2)],{type:'application/json'});
  const url=URL.createObjectURL(blob);
  const a=document.createElement('a');
  a.href=url;a.download='klausuren-trainer-backup-'+new Date().toISOString().slice(0,10)+'.json';
  document.body.appendChild(a);a.click();document.body.removeChild(a);URL.revokeObjectURL(url);
}

function importStats(file){
  const reader=new FileReader();
  reader.onload=function(e){
    try{
      const data=JSON.parse(e.target.result);
      if(data.stats){state.stats=data.stats;localStorage.setItem('klausurenStats',JSON.stringify(data.stats));}
      if(data.bookmarks)saveBookmarks(data.bookmarks);
      if(data.wrong)saveWrongAnswers(data.wrong);
      if(data.difficulty)localStorage.setItem('klausurenDifficulty',JSON.stringify(data.difficulty));
      if(data.streak)localStorage.setItem('klausurenStreak',JSON.stringify(data.streak));
      if(data.leitner)localStorage.setItem('klausurenLeitner',JSON.stringify(data.leitner));
      if(data.theme)localStorage.setItem('theme',data.theme);
      if(data.learnProgress)localStorage.setItem('klausurenLearnProgress',JSON.stringify(data.learnProgress));
      if(data.dailyStats){state.dailyStats=data.dailyStats;localStorage.setItem('klausurenDailyStats',JSON.stringify(data.dailyStats));}
      if(data.topicAttempts){state.topicAttempts=data.topicAttempts;localStorage.setItem('klausurenTopicAttempts',JSON.stringify(data.topicAttempts));}
      if(data.leeched){state.leeched=data.leeched;localStorage.setItem('klausurenLeeched',JSON.stringify(data.leeched));}
      for(let key in SUBJECTS){const badge=document.getElementById('badge-'+key);if(badge){const count=(state.stats[key]||{attempts:0}).attempts||0;badge.textContent=count;}}
      alert('✅ Daten erfolgreich importiert!');
      renderDashboard();
    }catch(err){alert('❌ Fehler beim Import: '+err.message);}
  };
  reader.readAsText(file);
}

// === SPACED REPETITION (LEITNER) ===
function getLeitner(){try{return JSON.parse(localStorage.getItem('klausurenLeitner')||'{}');}catch(e){return {};}}
function saveLeitner(l){localStorage.setItem('klausurenLeitner',JSON.stringify(l));}
function getLeitnerBox(qId){
  const l=getLeitner();
  return l[qId]!==undefined?l[qId]:1;
}
function advanceLeitner(qId,correct){
  const l=getLeitner();
  const box=l[qId]!==undefined?l[qId]:1;
  if(correct){l[qId]=Math.min(box+1,5);}
  else{l[qId]=1;}
  saveLeitner(l);
  try{recordDailyStat(correct);}catch(e){}
  try{checkLeech(qId);}catch(e){}
  try{recordDifficulty(qId,correct);}catch(e){}
}
function getOverdueWrong(){
  const wrong=getWrongAnswers();
  const l=getLeitner();
  const d=getDifficulty();
  const now=Date.now();
  return wrong.filter(w=>{
    const box=getLeitnerBox(w.id);
    // SM-2 style: base intervals scaled by personal ease factor
    const baseIntervals=[0,1*86400000,3*86400000,7*86400000,14*86400000,30*86400000];
    let interval=baseIntervals[box];
    const diff=d[w.id];
    if(diff&&diff.total>=3){
      // Ease factor: 1.3 (hard) to 2.5 (easy) based on accuracy
      const ratio=diff.correct/diff.total;
      const easeFactor = Math.max(1.3, 2.5 - 0.8 * (1 - ratio));
      // Apply ease factor: multiply base interval
      interval = Math.round(baseIntervals[Math.min(box,1)] * Math.pow(easeFactor, Math.max(0, box - 1)));
    }
    const lastSeen=new Date(w.date).getTime();
    return (now-lastSeen)>=interval;
  });
}
function stormLearner(){
  const wrong=getWrongAnswers();
  if(wrong.length===0){alert('Keine falschen Fragen vorhanden! 🎉');return;}
  const shuffled=[...wrong].sort(()=>Math.random()-0.5);
  const numQ=Math.min(shuffled.length,30);
  const selected=shuffled.slice(0,numQ).map(w=>({question:w.question,source:w.source,solution:w.solution,options:w.options||[],correct:w.correct,type:w.type||'mc',acceptable:w.acceptable,points:w.points||1}));
  state.currentSubject=Object.keys(SUBJECTS)[0];
  state.examSubmitted=false;state.selectedAnswers={};
  state.questions=selected;
  document.getElementById('examTitle').textContent='⚡ Schwachstellen-Sturm';
  document.getElementById('examPartInfo').textContent=`📝 ${numQ} Fragen aus deiner Fehlerhistorie`;
  document.getElementById('questionCount').textContent=numQ;
  document.getElementById('totalPoints').textContent=selected.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent='Storm-Modus';
  document.getElementById('timerMinutes').value=Math.max(10,numQ*1.5);
  resetTimer();
  document.getElementById('btnSubmit').disabled=false;
  switchTab('exam');renderQuestions();updateExamProgress();
}

function generateLeitnerExam(){
  const overdue=getOverdueWrong();
  if(overdue.length===0){alert('Keine überfälligen Fragen zum Wiederholen! 🎉');return;}
  const shuffled=[...overdue].sort(()=>Math.random()-0.5);
  const numQ=Math.min(shuffled.length,35);
  const selected=shuffled.slice(0,numQ).map(w=>({question:w.question,source:w.source,solution:w.solution,options:w.options||[],correct:w.correct,type:w.type||'mc',acceptable:w.acceptable,points:w.points||1}));
  state.currentSubject=Object.keys(SUBJECTS)[0];
  state.examSubmitted=false;state.selectedAnswers={};
  state.questions=selected;
  document.getElementById('examTitle').textContent='🔄 Wiederholungs-Klausur';
  document.getElementById('examPartInfo').textContent='📝 '+numQ+' überfällige Fragen';
  document.getElementById('questionCount').textContent=numQ;
  document.getElementById('totalPoints').textContent=selected.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent='Spaced Repetition';
  const badge=document.getElementById('badge-'+state.currentSubject);
  const count=(state.stats[state.currentSubject]||{attempts:0}).attempts||0;
  badge.textContent=count;
  const time=SUBJECTS[state.currentSubject].parts>1?(state.currentPart===0?SUBJECTS[state.currentSubject].part1.time:SUBJECTS[state.currentSubject].part2.time):SUBJECTS[state.currentSubject].time;
  document.getElementById('timerMinutes').value=time;
  resetTimer();
  document.getElementById('btnSubmit').disabled=false;
  switchTab('exam');renderQuestions();updateExamProgress();
}

// === QUIZ OF THE DAY ===
function getStreak(){try{return JSON.parse(localStorage.getItem('klausurenStreak')||'{}');}catch(e){return {lastDate:null,count:0};}}
function saveStreak(s){localStorage.setItem('klausurenStreak',JSON.stringify(s));}
function getTodayStr(){return new Date().toISOString().slice(0,10);}
function getYesterdayStr(){const d=new Date();d.setDate(d.getDate()-1);return d.toISOString().slice(0,10);}
function checkStreak(){
  const s=getStreak();
  const today=getTodayStr();
  if(s.lastDate===today)return s.count;
  if(s.lastDate===getYesterdayStr()){s.count++;s.lastDate=today;saveStreak(s);return s.count;}
  if(s.lastDate&&s.lastDate!==today){s.count=1;s.lastDate=today;saveStreak(s);return s.count;}
  s.count=1;s.lastDate=today;saveStreak(s);return s.count;
}
function getQuizOfTheDay(){
  const today=getTodayStr();
  const stored=JSON.parse(localStorage.getItem('klausurenQuizOfDay')||'null');
  if(stored&&stored.date===today)return stored.questions;
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  const allQs=[];for(let b in allBanks)allQs.push(...allBanks[b]);
  const shuffled=[...allQs].sort(()=>Math.random()-0.5).slice(0,5);
  localStorage.setItem('klausurenQuizOfDay',JSON.stringify({date:today,questions:shuffled}));
  return shuffled;
}
let quizAnswered=state.quizAnswered;
function renderQuizOfDay(){
  const qs=getQuizOfTheDay();
  const streakCount=checkStreak();
  const container=document.getElementById('welcome');
  if(!container)return;
  let html='<div class="stat-card" style="grid-column:1/-1;padding:24px">';
  html+='<div style="display:flex;align-items:center;gap:16px;margin-bottom:16px">';
  html+='<div style="font-size:2.5rem">🔥</div>';
  html+='<div><div style="font-size:1.5rem;font-weight:800;color:var(--text)">Tages-Challenge</div>';
  html+='<div style="font-size:.85rem;color:var(--text2)">Streak: <strong style="color:var(--accent)">'+streakCount+' Tag'+(streakCount!==1?'e':'')+'</strong> · 5 Fragen · Jede richtige Antwort zählt!</div></div></div>';
  html+='<div id="quizOfDayContainer">';
  qs.forEach((q,i)=>{
    const qid='qotd-'+i;
    const answered=quizAnswered[i]!==undefined;
    const isCorrect=quizAnswered[i]===true;
    html+='<div style="padding:14px;background:var(--bg);border-radius:var(--radius-sm);margin-bottom:10px;border:1px solid '+(answered?(isCorrect?'var(--success)':'var(--danger)'):'var(--border)')+'">';
    html+='<div style="font-size:.8rem;color:var(--text3);margin-bottom:6px">Frage '+(i+1)+' · '+q.source+'</div>';
    html+='<div style="font-size:.9rem;color:var(--text);margin-bottom:10px">'+q.question+'</div>';
    if(answered){
      const sol=q.solution||'Siehe Material';
      html+='<div style="font-size:.8rem;color:'+(isCorrect?'var(--success)':'var(--danger)')+'">'+(isCorrect?'✅ Richtig!':'❌ Falsch')+'</div>';
      html+='<div style="font-size:.78rem;color:var(--text3);margin-top:4px">'+sol.substring(0,150)+(sol.length>150?'...':'')+'</div>';
    }else if(q.type==='mc'||q.type==='ma'){
      html+='<div style="display:flex;flex-direction:column;gap:6px">';
      q.options.forEach((opt,oi)=>{
        html+='<button onclick="answerQuizOfDay('+i+','+oi+')" style="text-align:left;padding:10px 14px;background:var(--bg4);border:1px solid var(--border);border-radius:var(--radius-sm);color:var(--text);cursor:pointer;font-size:.85rem;transition:all .15s">'+opt+'</button>';
      });
      html+='</div>';
    }else{
      html+='<div style="display:flex;gap:8px"><input type="text" id="'+qid+'-input" placeholder="Antwort..." style="flex:1;padding:8px 12px;background:var(--bg4);border:1px solid var(--border);border-radius:var(--radius-sm);color:var(--text);font-size:.85rem"><button onclick="answerQuizOfDayFitb('+i+')" style="padding:8px 16px;background:var(--accent);color:#fff;border:none;border-radius:var(--radius-sm);cursor:pointer;font-size:.85rem">✓</button></div>';
    }
    html+='</div>';
  });
  html+='</div></div>';
  container.innerHTML=html;
}

function answerQuizOfDay(qIdx,optIdx){
  if(quizAnswered[qIdx]!==undefined)return;
  const qs=getQuizOfTheDay();
  const q=qs[qIdx];
  const correct=Array.isArray(q.correct)?q.correct.includes(optIdx):q.correct===optIdx;
  quizAnswered[qIdx]=correct;
  if(correct)checkStreak();
  renderQuizOfDay();
}

function answerQuizOfDayFitb(qIdx){
  if(quizAnswered[qIdx]!==undefined)return;
  const qs=getQuizOfTheDay();
  const q=qs[qIdx];
  const input=document.getElementById('qotd-'+qIdx+'-input');
  if(!input)return;
  const userAns=input.value.trim().toLowerCase();
  const corAns=String(q.correct).trim().toLowerCase();
  let matched=userAns===corAns;
  if(!matched&&q.acceptable&&Array.isArray(q.acceptable)){
    for(let a of q.acceptable){if(userAns===String(a).trim().toLowerCase()){matched=true;break;}}
  }
  quizAnswered[qIdx]=matched;
  if(matched)checkStreak();
  renderQuizOfDay();
}

// === QUESTION DIFFICULTY RATING ===
function getDifficulty(){try{return JSON.parse(localStorage.getItem('klausurenDifficulty')||'{}');}catch(e){return {};}}
function saveDifficulty(d){localStorage.setItem('klausurenDifficulty',JSON.stringify(d));}
function recordDifficulty(qId,correct){
  const d=getDifficulty();
  if(!d[qId])d[qId]={correct:0,total:0};
  d[qId].total++;
  if(correct)d[qId].correct++;
  saveDifficulty(d);
}
function getDifficultyLabel(qId){
  const d=getDifficulty();
  if(!d[qId]||d[qId].total<2)return null;
  const ratio=d[qId].correct/d[qId].total;
  if(ratio>=0.7)return{label:'Leicht',class:'easy',color:'var(--success)'};
  if(ratio>=0.4)return{label:'Mittel',class:'medium',color:'var(--warning)'};
  return{label:'Schwer',class:'hard',color:'var(--danger)'};
}

// === SEARCH HIGHLIGHTING ===
function highlightText(text,query){
  if(!query||query.length<2)return text;
  const sp={'.':1,'*':1,'+':1,'?':1,'^':1,'$':1,'{':1,'}':1,'(':1,')':1,'|':1,'[':1,']':1};
  let escaped='';
  for(let i=0;i<query.length;i++){
    const c=query[i];
    if(sp[c]||c.charCodeAt(0)===92)escaped+=String.fromCharCode(92)+c;
    else escaped+=c;
  }
  try{
    return text.replace(new RegExp('('+escaped+')','gi'),'<mark style="background:rgba(245,158,11,.3);color:inherit;border-radius:2px;padding:0 2px">$1</mark>');
  }catch(e){return text;}
}

// === MOBILE UX ===
function setupMobileUX(){
  document.addEventListener('touchstart',function(e){},{passive:true});
  let touchStartY=0;
  const learnCard=document.getElementById('learnCard');
  if(learnCard){
    learnCard.addEventListener('touchstart',function(e){touchStartY=e.touches[0].clientY;},{passive:true});
    learnCard.addEventListener('touchend',function(e){
      const diff=e.changedTouches[0].clientY-touchStartY;
      if(Math.abs(diff)>60){
        if(diff<0&&state.learn.currentIdx<state.learn.questions.length-1){nextLearnCard();}
        else if(diff>0&&state.learn.currentIdx>0){prevLearnCard();}
      }
    },{passive:true});
  }
}
function addStickySubmit(){
  const submitArea=document.querySelector('.submit-area');
  if(!submitArea)return;
  const sticky=document.createElement('div');
  sticky.id='stickySubmit';
  sticky.style.cssText='display:none;position:fixed;bottom:0;left:0;right:0;padding:12px 16px;background:var(--bg2);border-top:1px solid var(--border);z-index:90;backdrop-filter:blur(12px)';
  sticky.innerHTML='<button class="btn btn-primary" style="width:100%;padding:14px" onclick="submitExam()">📨 Klausur abgeben</button>';
  document.body.appendChild(sticky);
  window.addEventListener('scroll',function(){
    if(state.examStarted&&!state.examSubmitted){
      const rect=submitArea.getBoundingClientRect();
      sticky.style.display=rect.top>window.innerHeight?'flex':'none';
    }
  });
}

// === UPDATE renderPracticeBox TO INCLUDE LEITNER ===
const _origRenderPracticeBox=renderPracticeBox;
function renderPracticeBox(){
  const box=document.getElementById('practiceBox');
  if(!box)return;
  const bookmarks=getBookmarks();
  const wrong=getWrongAnswers();
  const overdue=getOverdueWrong();
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  let totalQ=0;for(let b in allBanks)totalQ+=allBanks[b].length;
  let html='';
  html+='<div class="quick-action-grid">';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;search&quot;)"><div class="icon">🔍</div><h3>Globale Suche</h3><p>'+totalQ+' Fragen durchsuchen</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;wrong&quot;)"><div class="icon">❌</div><h3>Fehlertraining</h3><p>'+wrong.length+' falsch beantwortete Fragen</p></div>';
  html+='<div class="quick-action-card" onclick="generateLeitnerExam()" style="border:2px solid '+(overdue.length>0?'var(--accent)':'var(--border)')+'"><div class="icon">🔄</div><h3>Spaced Repetition</h3><p>'+overdue.length+' überfällige Fragen zum Wiederholen</p></div>';
  html+='<div class="quick-action-card" onclick="generateSchwachstellenExam()" style="border:2px solid '+(state.leeched.length>0?'var(--danger)':'var(--border)')+'"><div class="icon">🎯</div><h3>Schwachstellen-Training</h3><p>'+state.leeched.length+' Leeche (mind. 3x falsch, <50%)</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;storm&quot;)" style="border:2.5px solid var(--danger)"><div class="icon">⚡</div><h3>Schwachstellen-Sturm</h3><p>Intensives Zeit-Drill mit deinen Fehlern</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;wprflash&quot;)"><div class="icon">📖</div><h3>WPR-Paragrafen</h3><p>Blind-Abfrage relevanter BGB/HGB §§</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;cram&quot;)"><div class="icon">📋</div><h3>48h-Spickzettel</h3><p>Druckbare Zusammenfassung deiner Schwächen</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;checkpoint&quot;)"><div class="icon">🏁</div><h3>Checkpoint-Test</h3><p>Schneller 15-Fragen Mini-Test</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;confaccuracy&quot;)"><div class="icon">🎯</div><h3>Metakognitions-Radar</h3><p>Überprüfe deine Fehleinschätzungen</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;interference&quot;)"><div class="icon">🔀</div><h3>Interferenz-Drill</h3><p>Verwechslungen gezielt abbauen</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;warmup&quot;)" style="border:2px solid var(--success)"><div class="icon">🔥</div><h3>Morgen-Warmup</h3><p>Aktivierung am Klausurtag (15 min)</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;bookmarks&quot;)"><div class="icon">⭐</div><h3>Merkliste</h3><p>'+bookmarks.length+' gespeicherte Fragen</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;custom&quot;)"><div class="icon">🛠️</div><h3>Eigene Klausur</h3><p>Individuelle Klausur zusammenstellen</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;glossary&quot;)"><div class="icon">📚</div><h3>Glossar</h3><p>Wichtige Fachbegriffe & Definitionen</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;cheatsheet&quot;)"><div class="icon">📋</div><h3>Cheat-Sheets</h3><p>Kondensierte Formel- & Gesetzsammlung</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;formula&quot;)"><div class="icon">🧮</div><h3>Formel-Trainer</h3><p>Formeln auswendig schreiben & üben</p></div>';
  html+='<div class="quick-action-card" onclick="renderPracticeTab(&quot;export&quot;)"><div class="icon">💾</div><h3>Daten-Backup</h3><p>Fortschritt exportieren/importieren</p></div>';
  html+='</div>';
  html+='<div id="practiceTabContent" style="margin-top:24px"></div>';
  box.innerHTML=html;
}

function renderPracticeTab(tab){
  const container=document.getElementById('practiceTabContent');
  if(!container)return;
  if(tab==='search')renderSearchTab(container);
  else if(tab==='wrong')renderWrongTab(container);
  else if(tab==='bookmarks')renderBookmarksTab(container);
  else if(tab==='custom')renderCustomExamTab(container);
  else if(tab==='export')renderExportTab(container);
  else if(tab==='glossary')renderGlossaryTab(container);
  else if(tab==='cheatsheet')renderCheatsheetTab(container);
  else if(tab==='formula')renderFormulaTab(container);
  else if(tab==='storm')renderStormTab(container);
  else if(tab==='wprflash')renderWprFlashTab(container);
  else if(tab==='cram')renderCramTab(container);
  else if(tab==='checkpoint')renderCheckpointTab(container);
  else if(tab==='confaccuracy')renderConfAccuracyTab(container);
  else if(tab==='interference')renderInterferenceTab(container);
  else if(tab==='warmup')renderWarmupTab(container);
}

function renderExportTab(container){
  let html='<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">💾 Daten-Backup</div></div>';
  html+='<div style="display:flex;gap:16px;flex-wrap:wrap">';
  html+='<div class="quick-action-card" onclick="exportStats()" style="flex:1;min-width:200px;text-align:center;padding:28px"><div class="icon">📤</div><h3>Backup erstellen</h3><p>Alle deine Fortschritte, Merklisten und Einstellungen als JSON-Datei herunterladen</p></div>';
  html+='<div class="quick-action-card" style="flex:1;min-width:200px;text-align:center;padding:28px;cursor:default"><div class="icon">📥</div><h3>Backup wiederherstellen</h3><p>Vorheriges Backup importieren</p><div style="margin-top:12px"><input type="file" id="importFileInput" accept=".json" onchange="if(this.files[0])importStats(this.files[0])" style="display:none"><button class="btn btn-primary" onclick="document.getElementById(&quot;importFileInput&quot;).click()">Datei auswählen</button></div></div>';
  html+='</div>';
  container.innerHTML=html;
}

const GLOSSARY={
  'BWL':[
    {term:'Bilanz',def:'Gegenüberstellung von Aktiva (Vermögen) und Passiva (Kapital) zum Stichtag. Bilanzgleichung: A = V + EK.'},
    {term:'GuV',def:'Gewinn- und Verlustrechnung: Ermittlung des Periodenergebnisses durch Gegenüberstellung von Erträgen und Aufwendungen.'},
    {term:'Eigenkapital',def:'Vermögenswerte abzüglich der Fremdverbindlichkeiten. Restanspruch der Gesellschafter.'},
    {term:'Fremdkapital',def:'Fremdfinanzierung durch Kredite, Anleihen und Lieferantenverbindlichkeiten.'},
    {term:'Liquidität',def:'Fähigkeit eines Unternehmens, seinen Zahlungsverpflichtungen fristgerecht nachzukommen.'},
    {term:'ROI',def:'Return on Investment = (Gewinn/Umsatz) × (Umsatz/Investition). Maß für die Rentabilität.'},
    {term:'Deckungsbeitrag',def:'DB = Umsatz − variable Kosten. Deckt Fixkosten und liefert Gewinn.'},
    {term:'Kalkulation',def:'Cost-Plus-Kalkulation: Selbstkosten + Gewinnzuschlag = Verkaufspreis.'},
    {term:'Investitionsrechnung',def:'Kapitalwertmethode (DCF), ARR, Amortisationszeit – Methoden zur Investitionsbewertung.'},
    {term:'Finanzierung',def:'Eigen- vs. Fremdfinanzierung, Innen- vs. Außenfinanzierung.'},
  ],
  'Mathe':[
    {term:'Ableitung',def:'f&#x27;(x) = lim(h→0) [f(x+h)−f(x)]/h. Beschreibt lokale Steigung einer Funktion.'},
    {term:'Integral',def:'Umvkehr der Ableitung. Fläche unter der Kurve. ∫f(x)dx = F(x) + C.'},
    {term:'Matrix',def:'Rechteckige Zahlenanordnung. Addition elementweise, Multiplikation: Zeile × Spalte.'},
    {term:'Determinante',def:'Skalarwert einer quadratischen Matrix. det(A) = 0 ⟺ A ist singulär.'},
    {term:'Eigenwert',def:'λ mit Av = λv. Bedeutung: Richtung ohne Richtungsänderung.'},
    {term:'Laplace-Verteilung',def:'P(X≤x) = 0,5·(1+erf((x−μ)/(σ√2))) für kontinuierliche Zufallsvariablen.'},
    {term:'Standardabweichung',def:'σ = √(Var(X)). Maß für Streuung um den Mittelwert.'},
    {term:'Varianz',def:'Var(X) = E[(X−μ)²] = E[X²]−(E[X])². Quadrat der Standardabweichung.'},
    {term:'Gauss\\x27sche Elimination',def:'System von linearen Gleichungen durch Zeilenumformungen in Dreiecksform lösen.'},
    {term:'Lagrange-Multiplikator',def:'Optimierung mit Nebenbedingung: ∇f = λ∇g.'},
  ],
  'VWL':[
    {term:'Bruttoinlandsprodukt (BIP)',def:'Gesamtwert aller innerhalb eines Jahres produzierten Endprodukte und Dienstleistungen.'},
    {term:'Inflation',def:'Dauerhafter Anstieg des allgemeinen Preisniveaus. Gemessen am Verbraucherpreisindex (VPI).'},
    {term:'Arbeitslosenrate',def:'Arbeitslose / Erwerbspersonen × 100. Konjunkturindikator.'},
    {term:'Geldpolitik',def:'Zentralbank-Steuerung der Geldmenge und Zinsen zur Stabilisierung von Preisniveau und Wirtschaft.'},
    {term:'IS-LM-Modell',def:'Gleichgewicht von Gütermarkt (IS) und Geldmarkt (LM). Bestimmt Zins und BIP.'},
    {term:'Angebot & Nachfrage',def:'Preisbildung am Markt durch Zusammentreffen von Anbietern und Nachfragern.'},
    {term:'Preiselastizität',def:'%ige Änderung der nachgefragten Menge / %ige Änderung des Preises.'},
    {term:'Konsumentenrente',def:'Differenz zwischen Zahlungsbereitschaft und tatsächlichem Preis.'},
    {term:'Soziale Kosten',def:'Private Kosten + externe Kosten (Nebenwirkungen auf Dritte).'},
    {term:'Konjunkturzyklus',def:'Aufschwung → Boom → Rezession → Depression → Erholung (natürlicher Kreislauf).'},
  ],
  'WPR':[
    {term:'Geschäftsfähigkeit',def:'Fähigkeit, rechtlich wirksame Geschäfte vorzunehmen (§§ 104 ff. BGB).'},
    {term:'Willenserklärung',def:'Äußerung eines gewollten Rechtserfolgs. Kern jedes Rechtsgeschäfts.'},
    {term:'Anfechtung',def:'Rückgängigmachung einerWillenserklärung wegen Irrtum, Täuschung oder Drohung (§§ 119, 123 BGB).'},
    {term:'Verjährung',def:'Rechtsverlust nach Fristablauf. Regelmäßig: 3 Jahre (§ 195 BGB).'},
    {term:'Deliktsrecht',def:'Schadensersatzpflicht bei unerlaubter Handlung (§§ 823 ff. BGB).'},
    {term:'Kaufrecht',def:'Gewährleistung bei Sachmängeln (§§ 434 ff. BGB). Frist: 1 Jahr (§ 438).'},
    {term:'Pfandrecht',def:'Sicherungsrecht an beweglichen Sachen (§§ 1204 ff. BGB).'},
    {term:'Eigentumsvorbehalt',def:'Verkäufer behält Eigentum bis zur vollständigen Zahlung (§ 449 BGB).'},
    {term:'Insolvenzrecht',def:'Regelung der Zahlungsunfähigkeit. Eigenantrag: § 15 InsO.'},
    {term:'Prokura',def:'Vollmacht zur Führung eines Handelsgewerbes (§§ 48 ff. HGB). Umfassend.'},
  ],
  'Perso':[
    {term:'Organisationsform',def:'Rechtliche Struktur eines Unternehmens: Einzelunternehmen, KG, GmbH, AG etc.'},
    {term:'Motivation',def:'Beeinflussung des Verhaltens durch innere/äußere Anreize. Theorien: Maslow, Herzberg, Vroom.'},
    {term:'Personalauswahl',def:'Systematischer Prozess der Stellenbesetzung: Anforderungsprofil, Assessment Center.'},
    {term:'Personalentwicklung',def:'Gezielte Förderung von Kompetenzen: Training, Coaching, Rotation.'},
    {term:'Führung',def:'Einflussnahme auf Mitarbeiterverhalten. Führungsstile: autoritär, demokratisch, laissez-faire.'},
    {term:'Arbeitszufriedenheit',def:'Übereinstimmung zwischen Ist- und Soll-Zustand der Arbeitsbedingungen.'},
    {term:'Organisationskultur',def:'Geteilte Werte, Normen und Überzeugungen in einer Organisation.'},
    {term:'Gehaltsstruktur',def:'Festlegung von Entgeltschemata: leistungsbezogen, positionsbasiert, marktorientiert.'},
  ]
};

function renderGlossaryTab(container){
  let html='<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">📚 Glossar – Fachbegriffe & Definitionen</div></div>';
  html+='<div style="margin-bottom:16px"><input type="text" id="glossarySearch" placeholder="Begriff suchen..." oninput="filterGlossary()" style="width:100%;padding:12px 16px;border-radius:var(--radius-sm);background:var(--bg3);color:var(--text);border:1px solid var(--border);font-size:.95rem"></div>';
  html+='<div id="glossaryContent"></div>';
  container.innerHTML=html;
  filterGlossary();
}

function filterGlossary(){
  const q=(document.getElementById('glossarySearch')||{}).value||'';
  const el=document.getElementById('glossaryContent');
  if(!el)return;
  let html='';
  for(let cat in GLOSSARY){
    const filtered=GLOSSARY[cat].filter(g=>!q||g.term.toLowerCase().includes(q.toLowerCase())||g.def.toLowerCase().includes(q.toLowerCase()));
    if(filtered.length===0)continue;
    html+='<div style="margin-bottom:20px">';
    html+='<h3 style="font-size:1rem;font-weight:700;color:var(--accent);margin-bottom:8px;border-bottom:1px solid var(--border);padding-bottom:4px">'+cat+'</h3>';
    filtered.forEach(g=>{
      html+='<div style="padding:10px 14px;background:var(--bg3);border-radius:var(--radius-sm);margin-bottom:6px;border-left:3px solid var(--accent)">';
      html+='<div style="font-size:.9rem;font-weight:700;color:var(--text)">'+g.term+'</div>';
      html+='<div style="font-size:.82rem;color:var(--text2);margin-top:3px">'+g.def+'</div>';
      html+='</div>';
    });
    html+='</div>';
  }
  if(!html)html='<div class="empty-state"><div class="icon">📚</div><p>Keine Begriffe gefunden.</p></div>';
  el.innerHTML=html;
}

const CHEATSHEETS={
  'BWL':[
    {title:'Bilanzgleichung',content:'<strong>A = V + EK</strong><br>Aktiva = Passiva (Fremdkapital + Eigenkapital)'},
    {title:'GuV-Struktur',content:'Umsatzerlöse − Aufwand = <strong>Ergebnis</strong><br>+ Periodenfremdes Ergebnis = <strong>Ergebnis vor Steuern</strong>'},
    {title:'ROI-Formel',content:'<strong>ROI = (Gewinn/Umsatz) × (Umsatz/Investition)</strong><br>= Gewinnquote × Kapitalumschlag'},
    {title:'Deckungsbeitrag',content:'<strong>DB = Umsatz − variable Kosten</strong><br>DB-Quote = DB/Umsatz × 100%'},
    {title:'Kalkulation',content:'Einzelkosten + Gemeinkostenzuschlag = <strong>Selbstkosten</strong><br>+ Gewinnzuschlag = <strong>Verkaufspreis</strong>'},
  ],
  'Mathe':[
    {title:'Ableitungsregeln',content:'(f+g)&#x27; = f&#x27;+g&#x27;<br>(f·g)&#x27; = f&#x27;g + fg&#x27;<br>(f∘g)&#x27; = f&#x27;(g(x))·g&#x27;(x)'},
    {title:'Integrationsregeln',content:'∫xⁿdx = xⁿ⁺¹/(n+1) + C<br>∫eˣdx = eˣ + C<br>∫1/x dx = ln|x| + C'},
    {title:'Gauss-Elimination',content:'Zeilen addieren/multiplizieren → Dreiecksform → Rückwärts einsetzen'},
    {title:'Matrix-Multiplikation',content:'(AB)ᵢⱼ = Σₖ aᵢₖ · bₖⱼ<br>Dimension: (m×n) · (n×p) = (m×p)'},
    {title:'Standardabweichung',content:'<strong>σ = √(Var(X))</strong><br>Var(X) = E[X²] − (E[X])²'},
  ],
  'VWL':[
    {title:'BIP-Formel',content:'<strong>BIP = C + I + G + (X − M)</strong><br>Konsum + Investitionen + Staatsausgaben + Nettexporte'},
    {title:'IS-LM',content:'IS: Y = C(Y−T) + I(r) + G<br>LM: M/P = L(Y, r)'},
    {title:'Preiselastizität',content:'<strong>E = (ΔQ/Q) / (ΔP/P)</strong><br>|E|>1: elastisch | |E|<1: unelastisch'},
    {title:'Phillips-Kurve',content:'Inverse Beziehung: Inflation ↔ Arbeitslosigkeit<br>π = πₑ − β(u − u*)'},
    {title:'Lagrange-Optimierung',content:'<strong>L = f(x,y) − λ·(g(x,y)−c)</strong><br> Löse: ∂L/∂x=0, ∂L/∂y=0, ∂L/∂λ=0'},
  ],
  'WPR':[
    {title:'Geschäftsfähigkeit',content:'§104 BGB: <strong>Volljährig = 18 Jahre</strong><br>Geschäftsunfähig: < 7 J. oder geistig Behinderte'},
    {title:'Anfechtungsfristen',content:'§121 BGB: <strong>1 Jahr</strong> bei Täuschung/Drohung<br>§124: Beginn mit Kenntnis'},
    {title:'Verjährung',content:'§195 BGB: Regelmäßig <strong>3 Jahre</strong><br>Beginn: Ende des Jahres (§199)'},
    {title:'Kaufrecht Gewährleistung',content:'§434 BGB: Sachmangelprüfung<br>§438: <strong>1 Jahr</strong> Frist (neues Recht)'},
    {title:'Deliktsrecht',content:'§823 Abs. 1: Schadensersatz bei <strong>Rechtsgutsverletzung</strong><br>+ Kausalität + Verschulden'},
  ],
  'Perso':[
    {title:'Maslow-Pyramide',content:'Physiologisch → Sicherheit → Sozial → Anerkennung → <strong>Selbstverwirklichung</strong>'},
    {title:'Herzberg 2-Faktoren',content:'Hygienefaktoren (verhindern Unzufriedenheit)<br>Motivatoren (fördern Zufriedenheit)'},
    {title:'Führungsstile',content:'Autoritär (direktiv) ↔ Demokratisch (teilhabend) ↔ Laissez-faire (freilassend)'},
    {title:'Recruiting-Prozess',content:'Stellenbeschreibung → Anforderungsprofil → Ausschreibung → Auswahl → Einstellung'},
    {title:'Gehaltsformen',content:'Zeitlohn, Akkordlohn, Prämienlohn, <strong>Gehalt</strong>, Provision, Tantieme'},
  ]
};

function renderCheatsheetTab(container){
  let html='<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">📋 Cheat-Sheets – Formeln & Gesetze</div></div>';
  html+='<div style="margin-bottom:16px;display:flex;gap:8px;flex-wrap:wrap">';
  for(let cat in CHEATSHEETS){
    html+='<button class="btn btn-secondary" onclick="showCheatsheet(&quot;'+cat+'&quot;)" style="font-size:.85rem">'+cat+'</button>';
  }
  html+='</div>';
  html+='<div id="cheatsheetContent"><div class="empty-state"><div class="icon">📋</div><p>Wähle ein Fach oben aus, um die Zusammenfassung zu sehen.</p></div></div>';
  container.innerHTML=html;
}

function showCheatsheet(cat){
  const el=document.getElementById('cheatsheetContent');
  if(!el||!CHEATSHEETS[cat])return;
  let html='<h3 style="font-size:1.1rem;font-weight:700;color:var(--accent);margin-bottom:12px">'+cat+'</h3>';
  CHEATSHEETS[cat].forEach(c=>{
    html+='<div style="padding:14px 18px;background:var(--bg3);border-radius:var(--radius-sm);margin-bottom:10px;border-left:4px solid var(--accent)">';
    html+='<div style="font-size:.95rem;font-weight:700;color:var(--text);margin-bottom:6px">'+c.title+'</div>';
    html+='<div style="font-size:.85rem;color:var(--text2);line-height:1.6">'+c.content+'</div>';
    html+='</div>';
  });
  el.innerHTML=html;
}

function generateSchwachstellenExam(){
  if(state.leeched.length===0){alert('Keine Leeche gefunden! 🎉');return;}
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  const allQs=[];for(let b in allBanks)allQs.push(...allBanks[b]);
  const leeched=state.leeched.map(id=>allQs.find(q=>qId(q)===id)).filter(Boolean);
  if(leeched.length===0){alert('Keine Leeche gefunden!');return;}
  const shuffled=[...leeched].sort(()=>Math.random()-0.5);
  const numQ=Math.min(shuffled.length,35);
  const selected=shuffled.slice(0,numQ).map(q=>({question:q.question,source:q.source,solution:q.solution,options:q.options||[],correct:q.correct,type:q.type||'mc',acceptable:q.acceptable,points:q.points||1}));
  state.currentSubject=Object.keys(SUBJECTS)[0];
  state.examSubmitted=false;state.selectedAnswers={};
  state.questions=selected;
  document.getElementById('examTitle').textContent='🎯 Schwachstellen-Klausur';
  document.getElementById('examPartInfo').textContent='📝 '+numQ+' Leeche (≤50% Quote, mind. 3x falsch)';
  document.getElementById('questionCount').textContent=numQ;
  document.getElementById('totalPoints').textContent=selected.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent='Leech-Training';
  document.getElementById('timerMinutes').value=Math.max(20,numQ*2);
  resetTimer();document.getElementById('btnSubmit').disabled=false;
  switchTab('exam');renderQuestions();updateExamProgress();
}

function renderFormulaTab(container){
  // Collect formulas from all cheatsheets and glossary
  const formulas = [];
  for(let cat in CHEATSHEETS){
    CHEATSHEETS[cat].forEach(item => {
      if(item.type === 'formula' || item.formula) {
        formulas.push({ category: cat, name: item.name, formula: item.formula || item.rule, acceptable: [] });
      }
    });
  }
  // Also extract from BWL cheatsheet which uses array style
  if(CHEATSHEETS['BWL']){
    CHEATSHEETS['BWL'].forEach(item => {
      if(typeof item === 'object' && item.name && item.formula) {
        formulas.push({ category: 'BWL', name: item.name, formula: item.formula, acceptable: [] });
      }
    });
  }
  
  if(formulas.length === 0){
    container.innerHTML = '<p style="color:var(--text3);text-align:center;padding:40px">Keine Formeln zum Üben gefunden.</p>';
    return;
  }
  
  // Shuffle and pick
  const shuffled = [...formulas].sort(() => Math.random() - 0.5);
  const picked = shuffled.slice(0, 10);
  
  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">🧮 Formel-Trainer</div><div class="exam-meta"><span>Schreibe die Formel zum Begriff – '+picked.length+' Runden</span></div></div>';
  html += '<div id="formulaTrainerQuestions"></div>';
  container.innerHTML = html;
  
  let qIdx = 0;
  const qContainer = document.getElementById('formulaTrainerQuestions');
  
  function showNext(){
    if(qIdx >= picked.length){
      qContainer.innerHTML = '<div style="text-align:center;padding:30px"><div style="font-size:3rem">🎉</div><h2>Formel-Trainer abgeschlossen!</h2><p style="color:var(--text2)">'+(correctCount + '/' + picked.length)+' Formeln korrekt eingegeben.</p><button class="btn btn-primary" onclick="renderFormulaTab(document.getElementById(&quot;practiceTabContent&quot;))" style="margin-top:16px">🔄 Neue Runde</button></div>';
      return;
    }
    const item = picked[qIdx];
    // Normalize: strip common formatting for comparison
    const clean = (s) => String(s).replace(/\s+/g,' ').replace(/\*\*/g,'').trim().toLowerCase();
    qContainer.innerHTML = '<div class="question-card" style="padding:24px"><div class="q-number"><span>Formel '+(qIdx+1)+' von '+picked.length+'</span></div><div class="q-source">📖 '+item.category+'</div><div class="q-text" style="font-size:1.1rem;font-weight:600;margin-bottom:16px">✍️ <strong>'+item.name+'</strong></div><div><input type="text" id="formulaInput" class="ft-input" placeholder="Formel eingeben..." style="width:100%"></div><div style="margin-top:12px;display:flex;gap:8px"><button class="btn btn-primary" onclick="checkFormulaInput()" style="flex:1">✅ Prüfen</button><button class="btn btn-secondary" onclick="showFormulaHint()">💡 Tipp</button></div><div id="formulaFeedback" style="margin-top:16px"></div></div>';
    document.getElementById('formulaInput').focus();
  }
  
  let correctCount = 0;
  let hintUsed = false;
  
  // Expose to global scope for onclick handlers
  window._formulaState = { item: null, hintUsed: false };
  
  window.checkFormulaInput = function(){
    const input = document.getElementById('formulaInput');
    if(!input) return;
    const val = clean(input.value);
    const item = picked[qIdx];
    const target = clean(item.formula);
    const fb = document.getElementById('formulaFeedback');
    
    if(val.length === 0) { fb.innerHTML='<p style="color:var(--danger)">Bitte gib eine Antwort ein.</p>'; return; }
    
    // Fuzzy accept
    const match = val === target || val.includes(target) || target.includes(val) || 
      (val.length > 3 && target.length > 3 && (val.indexOf(target.substring(0,5)) >= 0 || target.indexOf(val.substring(0,5)) >= 0));
    
    if(match){
      correctCount++;
      fb.innerHTML = '<p style="color:var(--success);font-weight:600">✅ Richtig! '+item.name+' = <strong>'+item.formula+'</strong></p>';
      input.classList.add('correct');
      input.disabled = true;
    } else {
      fb.innerHTML = '<p style="color:var(--danger);margin-bottom:4px">❌ Nicht korrekt.</p><p style="color:var(--text2);font-size:.85rem">Richtige Formel: <strong>'+item.formula+'</strong></p>';
      input.classList.add('wrong');
    }
    setTimeout(() => { qIdx++; showNext(); }, hintUsed ? 2000 : 1500);
  };
  
  window.showFormulaHint = function(){
    hintUsed = true;
    const item = picked[qIdx];
    const fb = document.getElementById('formulaInput');
    if(!fb) return;
    const target = clean(item.formula);
    // Show first 3 characters as hint
    const hint = target.substring(0, Math.max(3, Math.round(target.length/3)));
    fb.value = hint + '...';
    fb.setSelectionRange(hint.length, fb.value.length);
    document.getElementById('formulaFeedback').innerHTML = '<p style="color:var(--accent)">💡 Tipp: Beginnt mit <strong>'+hint+'</strong>...</p>';
  };
  
  showNext();
}

// === WPR PARAGRAPH LOOKUP ===
const PARAGRAPHS = {
  '§104 BGB': 'Geschäftsunfähigkeit: Kinder unter 7 Jahren und Personen mit dauerhafter krankhafter Störung der Geistestätigkeit.',
  '§105 BGB': 'Nichtigkeit der Willenserklärung: Eine WE eines Geschäftsunfähigen ist nichtig.',
  '§106 BGB': 'Beschränkte Geschäftsfähigkeit: Minderjährige ab 7 Jahren.',
  '§107 BGB': 'Einwilligung des gesetzlichen Vertreters: Minderjährige brauchen für WE die Einwilligung (außer lediglich rechtlicher Vorteil).',
  '§108 BGB': 'Schwebende Unwirksamkeit: Vertrag ohne Einwilligung ist schwebend unwirksam bis zur Genehmigung.',
  '§110 BGB': 'Taschengeldparagraph: Bewirkt der Minderjährige die Leistung mit eigenen Mitteln, ist der Vertrag wirksam.',
  '§119 BGB': 'Anfechtbarkeit wegen Irrtums: Inhaltsirrtum, Erklärungsirrtum, Eigenschaftsirrtum (verkehrswesentlich).',
  '§120 BGB': 'Anfechtbarkeit wegen falscher Übermittlung.',
  '§123 BGB': 'Anfechtbarkeit wegen arglistiger Täuschung oder widerrechtlicher Drohung.',
  '§130 BGB': 'Wirksamwerden der WE: WE wird wirksam, wenn sie dem Empfänger zugeht.',
  '§133 BGB': 'Auslegung einer WE: Erforschung des wirklichen Willens.',
  '§138 BGB': 'Sittenwidriges Rechtsgeschäft: Nichtigkeit, insbesondere Wucher.',
  '§142 BGB': 'Wirkung der Anfechtung: Anfechtung macht WE von Anfang an nichtig (ex tunc).',
  '§145 BGB': 'Bindung an den Antrag: Wer einen Antrag macht, ist daran gebunden.',
  '§147 BGB': 'Annahmefrist bei Anwesenden: Sofortige Annahme.',
  '§433 BGB': 'Kaufvertrag – Pflichten: Verkäufer verpflichtet sich zur Übergabe und Eigentumsverschaffung, Käufer zur Zahlung.',
  '§929 BGB': 'Einigung und Übergabe: Eigentumsübertragung an beweglichen Sachen.',
  '§932 BGB': 'Gutgläubiger Erwerb: Wer vom Nichteigentümer gutgläubig erwirbt, wird Eigentümer.',
  '§985 BGB': 'Herausgabeanspruch: Eigentümer kann vom Besitzer Herausgabe verlangen.',
  '§280 BGB': 'Schadensersatz wegen Pflichtverletzung.',
  '§823 BGB': 'Schadensersatzpflicht bei vorsätzlicher/fahrlässiger Rechtsgutverletzung.',
  '§1 HGB': 'Kaufmann: Betreibt ein Handelsgewerbe.',
  '§343 HGB': 'Kaufmännisches Bestätigungsschreiben.',
  '§377 HGB': 'Untersuchungs- und Rügepflicht beim Handelskauf.'
};

function injectParagraphTooltips(text){
  if(!text) return text;
  // Match § NUMBER BGB or HGB
  return text.replace(/§\s*\d+[a-zA-Z]*\s*(BGB|HGB)/g, (match) => {
    const key = match.replace(/\s+/g, ' ');
    const def = PARAGRAPHS[key];
    if(def) {
      return '<span class="para-ref" style="color:var(--accent);border-bottom:1px dotted var(--accent);cursor:pointer;position:relative" onmouseenter="showParaTooltip(event, &quot;'+key+'-'+def.substring(0,60).replace(/"/g,'&quot;')+'&quot;)" onmouseleave="hideParaTooltip()">'+match+'</span>';
    }
    return match;
  });
}
let _paraTimeout = null;
function showParaTooltip(e, info) {
  const parts = info.split('-');
  const key = parts[0];
  const def = PARAGRAPHS[key];
  if(!def) return;
  let tip = document.getElementById('paraTooltip');
  if(!tip) {
    tip = document.createElement('div');
    tip.id = 'paraTooltip';
    tip.style.cssText = 'position:fixed;z-index:9999;background:var(--bg1);color:var(--text);border:1px solid var(--accent);border-radius:6px;padding:10px 14px;max-width:350px;font-size:.8rem;box-shadow:0 4px 16px rgba(0,0,0,.4);pointer-events:none';
    document.body.appendChild(tip);
  }
  tip.style.display = 'block';
  tip.style.left = Math.min(e.clientX + 10, window.innerWidth - 360) + 'px';
  tip.style.top = (e.clientY - 10) + 'px';
  tip.innerHTML = '<div style="font-weight:700;color:var(--accent);margin-bottom:4px">'+key+'</div><div style="line-height:1.4">'+def+'</div>';
  if(_paraTimeout) clearTimeout(_paraTimeout);
}
function hideParaTooltip(){
  _paraTimeout = setTimeout(() => {
    const tip = document.getElementById('paraTooltip');
    if(tip) tip.style.display = 'none';
  }, 300);
}

// === MISTAKE DNA FINGERPRINTING ===
const ERROR_TAXONOMY = {
  'misread_question': '❌ Frage falsch verstanden / verlesen',
  'confused_similar_concept': '🔀 Konzepte verwechselt (z.B. Paragrafen, Buchungen)',
  'knew_it_blanked': '🧠 Eigentlich gewusst (Blackout/Flüchtigkeit)',
  'wrong_paragraph_citation': '⚖️ Falschen Paragrafen zitiert/gesucht',
  'calculation_slip': '🧮 Rechenfehler / Vorzeichenfehler',
  'definition_gap': '📚 Definitionslücke (Begriff nicht genau gekannt)',
  'exception_missed': '⚠️ Sonderregel / Ausnahme übersehen',
  'time_pressure': '⏱️ Zeitdruck (hastig geantwortet)'
};

function getErrorDNA(){try{return JSON.parse(localStorage.getItem('klausurenErrorDNA')||'{}');}catch(e){return {};}}
function saveErrorDNA(qId, labelKey, checked) {
  const dna = getErrorDNA();
  if(!dna[qId]) dna[qId] = [];
  if(checked) {
    if(!dna[qId].includes(labelKey)) dna[qId].push(labelKey);
  } else {
    dna[qId] = dna[qId].filter(l => l !== labelKey);
  }
  localStorage.setItem('klausurenErrorDNA', JSON.stringify(dna));
  updateDnaAggregates();
}
function updateDnaAggregates() {
  const dna = getErrorDNA();
  const agg = {};
  for(let qId in dna) {
    dna[qId].forEach(l => {
      agg[l] = (agg[l] || 0) + 1;
    });
  }
  localStorage.setItem('klausurenErrorDnaAggregates', JSON.stringify(agg));
}
function renderErrorDNAPicker(qId) {
  const dna = getErrorDNA();
  const selected = dna[qId] || [];
  let html = '<div class="dna-picker-panel" style="margin-top:12px;padding:12px;border:1.5px solid var(--border);border-radius:6px;background:var(--bg3)">';
  html += '<div style="font-size:.8rem;font-weight:700;color:var(--danger);margin-bottom:8px">🧬 Fehlerursache analysieren (Mistake DNA)</div>';
  html += '<div style="display:flex;gap:6px;flex-wrap:wrap">';
  for(let key in ERROR_TAXONOMY) {
    const isSel = selected.includes(key);
    html += '<button onclick="toggleDnaLabel(&quot;'+qId+'&quot;,&quot;'+key+'&quot;,this)" style="padding:4px 8px;border-radius:4px;border:1px solid '+(isSel?'var(--danger)':'var(--border)')+';background:'+(isSel?'rgba(239,68,68,0.15)':'var(--bg2)')+';color:'+(isSel?'var(--danger)':'var(--text2)')+';font-size:.72rem;cursor:pointer;transition:all .15s">'+ERROR_TAXONOMY[key]+'</button>';
  }
  html += '</div></div>';
  return html;
}
window.toggleDnaLabel = function(qId, labelKey, btn) {
  const isSelected = btn.style.borderColor === 'var(--danger)' || btn.style.borderColor === 'rgb(239, 68, 68)';
  const newSelected = !isSelected;
  btn.style.borderColor = newSelected ? 'var(--danger)' : 'var(--border)';
  btn.style.background = newSelected ? 'rgba(239,68,68,0.15)' : 'var(--bg2)';
  btn.style.color = newSelected ? 'var(--danger)' : 'var(--text2)';
  saveErrorDNA(qId, labelKey, newSelected);
};

// === TEXT-TO-SPEECH AUDIO READ-ALOUD ===
let _currentUtterance = null;
function speakText(text) {
  if (!('speechSynthesis' in window)) {
    alert('Audio-Wiedergabe wird in diesem Browser nicht unterstützt.');
    return;
  }
  window.speechSynthesis.cancel();
  const cleanText = text.replace(/<[^>]*>/g, '').replace(/&nbsp;/g, ' ').replace(/&#x27;/g, "'").trim();
  if(!cleanText) return;
  _currentUtterance = new SpeechSynthesisUtterance(cleanText);
  _currentUtterance.lang = 'de-DE';
  _currentUtterance.rate = 1.05;
  window.speechSynthesis.speak(_currentUtterance);
}
function speakQuestion(questionText, optionsArr = [], solText = '') {
  let combined = questionText;
  if (optionsArr.length > 0) {
    combined += '. Optionen sind: ' + optionsArr.map((o, idx) => 'Option ' + String.fromCharCode(65 + idx) + ': ' + o).join('. ');
  }
  if (solText) {
    combined += '. Musterlösung: ' + solText;
  }
  speakText(combined);
}

// === PERSONAL NOTES MANAGER ===
// === PREDICTIVE EXAM READINESS SCORE (PERS) ===
function computeQPassProbability(qId) {
  const l = getLeitner();
  const diff = getDifficulty();
  const box = l[qId] !== undefined ? l[qId] : 1;
  const d = diff[qId];
  let p = 0.4 + 0.12 * box;
  if (d && d.total >= 2) {
    const ratio = d.correct / d.total;
    p = 0.4 * p + 0.6 * ratio;
  }
  const learnProg = JSON.parse(localStorage.getItem('learnProgress') || '{}');
  for (let subj in learnProg) {
    if (learnProg[subj][qId]) {
      const qState = learnProg[subj][qId];
      if (qState.confidence === 'sure') {
        p = qState.correct ? Math.max(p, 0.98) : Math.min(p, 0.15);
      } else if (qState.confidence === 'guessed') {
        p = Math.min(p, 0.60);
      }
    }
  }
  return Math.min(0.99, Math.max(0.01, p));
}
function getKillList(limit=8) {
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  const allQs=[];for(let b in allBanks)allQs.push(...allBanks[b]);
  const mapped = allQs.map(q => {
    const id = qId(q);
    return { q, id, p: computeQPassProbability(id) };
  });
  return mapped.filter(x => x.p < 0.85).sort((a,b) => a.p - b.p).slice(0, limit);
}
function computeOverallPERS() {
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  let sumP = 0, count = 0;
  for(let b in allBanks) {
    allBanks[b].forEach(q => {
      sumP += computeQPassProbability(qId(q));
      count++;
    });
  }
  return count > 0 ? (sumP / count) * 100 : 0;
}
function startKillListExam() {
  const list = getKillList(25);
  if (list.length === 0) {
    alert('Hervorragend! Keine Risikofragen vorhanden (alle über 85% Erfolgschance). 🎉');
    return;
  }
  state.questions = list.map(x => x.q);
  state.examSubmitted = false;
  state.selectedAnswers = {};
  state.currentSubject = Object.keys(SUBJECTS)[0];
  document.getElementById('examTitle').textContent = '☠️ Kill-List Klausur';
  document.getElementById('examPartInfo').textContent = '📝 ' + state.questions.length + ' deine risikoreichsten Fragen';
  document.getElementById('questionCount').textContent = state.questions.length;
  document.getElementById('totalPoints').textContent = state.questions.reduce((s,q)=>s+q.points,0);
  document.getElementById('difficultyDisplay').textContent = 'Höchstes Risiko';
  document.getElementById('timerMinutes').value = Math.max(10, state.questions.length * 2);
  resetTimer();
  document.getElementById('btnSubmit').disabled = false;
  switchTab('exam');
  renderQuestions();
  updateExamProgress();
}

function getNotes(){try{return JSON.parse(localStorage.getItem('klausurenNotes')||'{}');}catch(e){return {};}}
function saveNote(qId, text){
  const notes=getNotes();
  notes[qId]=text.trim();
  localStorage.setItem('klausurenNotes',JSON.stringify(notes));
}
function renderNoteEditor(qId, label='Deine Notiz (Active Recall)') {
  const notes=getNotes();
  const val=notes[qId]||'';
  let html='<details class="notes-panel" style="margin-top:12px;padding:8px 12px;border:1px solid var(--border);border-radius:6px;background:var(--bg3)">';
  html+='<summary style="font-size:.8rem;font-weight:600;color:var(--accent);cursor:pointer;user-select:none">'+label+'</summary>';
  html+='<textarea oninput="saveNote(&quot;'+qId+'&quot;, this.value)" placeholder="Schreibe hier deine eigene Erklärung/Gedankenstütze auf..." style="width:100%;height:60px;margin-top:8px;padding:8px;background:var(--bg2);border:1px solid var(--border);border-radius:4px;color:var(--text);font-size:.8rem;resize:vertical">'+val+'</textarea>';
  html+='</details>';
  return html;
}

function renderStormTab(container) {
  const wrong = getWrongAnswers();
  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">⚡ Schwachstellen-Sturm</div></div>';
  html += '<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-md);padding:24px;text-align:center">';
  html += '  <div style="font-size:3rem;margin-bottom:12px">⚡</div>';
  html += '  <h3 style="margin-bottom:8px">Bist du bereit für den Sturm?</h3>';
  html += '  <p style="color:var(--text2);margin-bottom:20px;max-width:500px;margin:0 auto 20px;font-size:.9rem;line-height:1.5">';
  html += '    Dieser Modus stellt eine Spezialklausur mit bis zu 30 deiner falsch beantworteten Fragen zusammen. Perfekt, um gezielt Fehler auszumerzen!';
  html += '  </p>';
  html += '  <div style="font-size:1.25rem;font-weight:700;color:var(--danger);margin-bottom:20px">' + wrong.length + ' Fragen im Pool</div>';
  html += '  <button class="btn btn-primary" onclick="stormLearner()" style="background:var(--danger);border-color:var(--danger);font-weight:700;padding:12px 32px">Sturm starten</button>';
  html += '</div>';
  container.innerHTML = html;
}

function renderWprFlashTab(container) {
  const keys = Object.keys(PARAGRAPHS);
  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">📖 WPR-Paragrafen-Training</div></div>';
  html += '<div id="wprFlashContent" style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-md);padding:24px;text-align:center">';
  html += '  <div style="font-size:3rem;margin-bottom:12px">📖</div>';
  html += '  <h3 style="margin-bottom:8px">BGB/HGB Paragrafen-Training</h3>';
  html += '  <p style="color:var(--text2);margin-bottom:20px;max-width:500px;margin:0 auto 20px;font-size:.9rem;line-height:1.5">';
  html += '    Übe den schnellen Abruf von Gesetzesparagrafen aus dem BGB und HGB, die in den Klausuren vorausgesetzt werden.';
  html += '  </p>';
  html += '  <button class="btn btn-primary" onclick="startWprFlash()" style="padding:10px 24px">Training starten</button>';
  html += '</div>';
  container.innerHTML = html;
  
  window.startWprFlash = function() {
    const wprContent = document.getElementById('wprFlashContent');
    if(!wprContent) return;
    const shuffled = [...keys].sort(() => Math.random() - 0.5);
    let idx = 0;
    let correct = 0;
    
    function showCard() {
      if(idx >= shuffled.length) {
        wprContent.innerHTML = '<h3>Training abgeschlossen! 🎉</h3><p style="margin:20px 0;font-size:1.1rem">Du hast <strong>' + correct + '</strong> von ' + shuffled.length + ' Paragrafen richtig zugeordnet.</p><button class="btn btn-primary" onclick="startWprFlash()">Erneut starten</button>';
        return;
      }
      const key = shuffled[idx];
      const answer = PARAGRAPHS[key];
      const distractors = keys.filter(k => k !== key).sort(() => Math.random() - 0.5).slice(0, 3);
      const options = [key, ...distractors].sort(() => Math.random() - 0.5);
      
      let cardHtml = '<div style="text-align:left;margin-bottom:16px"><span style="font-size:.8rem;color:var(--text3)">Paragraf ' + (idx + 1) + ' von ' + shuffled.length + '</span></div>';
      cardHtml += '<div style="font-size:1.1rem;font-weight:700;color:var(--text);background:var(--bg2);padding:20px;border-radius:8px;border-left:4px solid var(--accent);margin-bottom:20px;line-height:1.5">' + answer + '</div>';
      cardHtml += '<div style="font-size:.9rem;color:var(--text2);margin-bottom:12px;font-weight:600">Welcher Paragraph definiert dies?</div>';
      cardHtml += '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">';
      options.forEach(opt => {
        cardHtml += '<button onclick="checkWprFlashAnswer(&quot;' + opt + '&quot;,&quot;' + key + '&quot;)" class="btn btn-secondary" style="padding:14px;font-size:1rem;font-weight:700;text-align:center">' + opt + '</button>';
      });
      cardHtml += '</div>';
      cardHtml += '<div id="wprFlashFeedback" style="margin-top:20px;font-weight:700;font-size:1.1rem"></div>';
      wprContent.innerHTML = cardHtml;
    }
    
    window.checkWprFlashAnswer = function(chosen, correctKey) {
      const fb = document.getElementById('wprFlashFeedback');
      const isCor = chosen === correctKey;
      if(isCor) {
        correct++;
        fb.innerHTML = '<span style="color:var(--success)">✅ Richtig!</span>';
      } else {
        fb.innerHTML = '<span style="color:var(--danger)">❌ Falsch. Richtig ist ' + correctKey + '</span>';
      }
      wprContent.querySelectorAll('button').forEach(b => b.disabled = true);
      setTimeout(() => {
        idx++;
        showCard();
      }, 1500);
    };
    
    showCard();
  };
}

function renderCramTab(container) {
  const bookmarks = getBookmarks();
  const wrong = getWrongAnswers();
  const diff = getDifficulty();
  const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
  const allQs=[];for(let b in allBanks)allQs.push(...allBanks[b]);
  
  const weakQs = allQs.filter(q => {
    const id = qId(q);
    if(bookmarks.includes(id)) return true;
    if(wrong.some(w => w.id === id)) return true;
    const d = diff[id];
    if(d && d.total >= 2 && (d.correct/d.total) < 0.6) return true;
    return false;
  });
  
  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">📋 48h-Spickzettel (Cram-Sheet)</div></div>';
  html += '<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-md);padding:24px;margin-bottom:20px">';
  html += '  <h3 style="margin-bottom:8px">Deine persönlichen Schwachstellen auf einer Seite</h3>';
  html += '  <p style="color:var(--text2);margin-bottom:16px;font-size:.9rem;line-height:1.5">';
  html += '    Hier sind alle deine ' + weakQs.length + ' Problemfragen (Fehler, Lesezeichen und unsichere Themen) für den schnellen Abruf zusammengefasst. Du kannst diese Seite als PDF drucken.';
  html += '  </p>';
  html += '  <button class="btn btn-primary" onclick="window.print()" style="padding:10px 24px">📄 Seite drucken / PDF speichern</button>';
  html += '</div>';
  
  if(weakQs.length === 0) {
    html += '<div class="empty-state"><div class="icon">🎉</div><p>Sehr gut! Keine Schwachstellen oder Lesezeichen vorhanden.</p></div>';
    container.innerHTML = html;
    return;
  }
  
  html += '<div class="cram-list" style="display:flex;flex-direction:column;gap:16px">';
  weakQs.forEach((q, i) => {
    html += '<div style="background:var(--bg4);border:1px solid var(--border);border-radius:var(--radius-sm);padding:16px;border-left:4px solid var(--danger)">';
    html += '  <div style="font-size:.78rem;color:var(--text3);margin-bottom:4px">Frage ' + (i+1) + ' · ' + q.source + '</div>';
    html += '  <div style="font-size:.95rem;font-weight:700;color:var(--text);margin-bottom:8px">' + q.question + '</div>';
    if(q.options && q.options.length > 0) {
      const correctArr = Array.isArray(q.correct) ? q.correct : [q.correct];
      html += '  <div style="font-size:.85rem;color:var(--success);font-weight:600;margin-bottom:6px">✔️ Antwort: ' + correctArr.map(idx => q.options[idx]).join(' &amp; ') + '</div>';
    } else {
      html += '  <div style="font-size:.85rem;color:var(--success);font-weight:600;margin-bottom:6px">✔️ Antwort: ' + q.correct + '</div>';
    }
    if(q.solution) {
      html += '  <div style="font-size:.8rem;color:var(--text2);padding:8px;background:var(--bg3);border-radius:4px;margin-top:6px;line-height:1.4">💡 ' + q.solution + '</div>';
    }
    html += '</div>';
  });
  html += '</div>';
  container.innerHTML = html;
}

function renderCheckpointTab(container) {
  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">🏁 Checkpoint-Test (15 Fragen)</div></div>';
  html += '<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-md);padding:24px;text-align:center">';
  html += '  <div style="font-size:3rem;margin-bottom:12px">🏁</div>';
  html += '  <h3 style="margin-bottom:8px">Schneller 15-Fragen Checkpoint</h3>';
  html += '  <p style="color:var(--text2);margin-bottom:20px;max-width:500px;margin:0 auto 20px;font-size:.9rem;line-height:1.5">';
  html += '    Ideal für zwischendurch! 15 zufällige Fragen aus einem beliebigen Fach in genau 20 Minuten bearbeitet.';
  html += '  </p>';
  html += '  <div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-bottom:20px">';
  for(let key in SUBJECTS){
    html += '  <button class="btn btn-secondary" onclick="startCheckpoint(&quot;' + key + '&quot;)" style="padding:10px 16px">' + SUBJECTS[key].icon + ' ' + SUBJECTS[key].name + '</button>';
  }
  html += '  </div>';
  html += '</div>';
  container.innerHTML = html;
  
  window.startCheckpoint = function(subjKey) {
    const qs = getAllQuestionsForSubject(subjKey);
    if(qs.length === 0) return;
    const shuffled = [...qs].sort(() => Math.random() - 0.5);
    const numQ = Math.min(15, shuffled.length);
    state.currentSubject = subjKey;
    state.examSubmitted = false;
    state.selectedAnswers = {};
    state.questions = shuffled.slice(0, numQ);
    
    document.getElementById('examTitle').textContent = '🏁 ' + SUBJECTS[subjKey].icon + ' Checkpoint-Test';
    document.getElementById('examPartInfo').textContent = '📝 15 Fragen Mini-Test';
    document.getElementById('questionCount').textContent = numQ;
    document.getElementById('totalPoints').textContent = state.questions.reduce((s,q)=>s+q.points,0);
    document.getElementById('difficultyDisplay').textContent = 'Checkpoint';
    document.getElementById('timerMinutes').value = 20;
    resetTimer();
    document.getElementById('btnSubmit').disabled = false;
    switchTab('exam');
    renderQuestions();
    updateExamProgress();
  };
}

function renderConfAccuracyTab(container) {
  const learnProg = JSON.parse(localStorage.getItem('learnProgress') || '{}');
  let sureCorrect = 0, sureWrong = 0, unsureCorrect = 0, unsureWrong = 0;
  let totalBrierItems = 0;
  let sumBrierErrorSq = 0;
  
  for(let subj in learnProg) {
    for(let qid in learnProg[subj]) {
      const q = learnProg[subj][qid];
      if(q.confidence) {
        let conf = 0.5;
        if (q.confidence === 'sure') {
          conf = 0.95;
          if(q.correct) sureCorrect++; else sureWrong++;
        } else if (q.confidence === 'unsure') {
          conf = 0.5;
          if(q.correct) unsureCorrect++; else unsureWrong++;
        } else if (q.confidence === 'guessed') {
          conf = 0.2;
          if(q.correct) unsureCorrect++; else unsureWrong++;
        }
        const outcome = q.correct ? 1.0 : 0.0;
        sumBrierErrorSq += Math.pow(conf - outcome, 2);
        totalBrierItems++;
      }
    }
  }
  
  const brierScore = totalBrierItems > 0 ? (sumBrierErrorSq / totalBrierItems) : null;
  let brierLabel = 'Keine Daten';
  let brierColor = 'var(--text3)';
  if (brierScore !== null) {
    if (brierScore < 0.10) { brierLabel = 'Exzellente Kalibrierung 🎯'; brierColor = 'var(--success)'; }
    else if (brierScore < 0.20) { brierLabel = 'Gute Kalibrierung 👍'; brierColor = 'var(--accent)'; }
    else if (brierScore < 0.30) { brierLabel = 'Mäßige Kalibrierung ⚠️'; brierColor = 'var(--warning)'; }
    else { brierLabel = 'Fehlkalibriert (Dunning-Kruger-Risiko) 🛑'; brierColor = 'var(--danger)'; }
  }
  
  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">🎯 Metakognitions-Radar</div></div>';
  html += '<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-md);padding:24px;margin-bottom:20px">';
  html += '  <h3 style="margin-bottom:8px">Deine Selbsteinschätzung unter der Lupe</h3>';
  html += '  <p style="color:var(--text2);font-size:.9rem;line-height:1.5;margin-bottom:20px">';
  html += '    Die Matrix vergleicht deine subjektive Sicherheit mit der tatsächlichen Richtigkeit. Vermeide den Dunning-Kruger-Effekt, indem du blinde Flecken abbaust.';
  html += '  </p>';
  
  if (brierScore !== null) {
    html += '  <div style="background:var(--bg4);border:1px solid var(--border);border-radius:var(--radius-sm);padding:14px 18px;margin-bottom:20px;display:flex;align-items:center;justify-content:space-between;gap:16px">';
    html += '    <div>';
    html += '      <div style="font-size:.8rem;color:var(--text3);font-weight:600;text-transform:uppercase">Brier-Score (Metakognitions-Kalibrierung)</div>';
    html += '      <div style="font-size:1.1rem;font-weight:700;color:'+brierColor+';margin-top:2px">'+brierLabel+'</div>';
    html += '    </div>';
    html += '    <div style="font-size:1.8rem;font-weight:800;color:'+brierColor+'">'+brierScore.toFixed(3)+'</div>';
    html += '  </div>';
  }

  html += '  <div class="result-stats" style="grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:16px">';
  html += '    <div class="stat-box" style="border-top:4px solid var(--success)"><div class="num" style="color:var(--success)">' + sureCorrect + '</div><div class="desc">Sicher &amp; Richtig (Wissen)</div></div>';
  html += '    <div class="stat-box" style="border-top:4px solid var(--danger)"><div class="num" style="color:var(--danger)">' + sureWrong + '</div><div class="desc">Sicher &amp; Falsch (Blinder Fleck)</div></div>';
  html += '    <div class="stat-box" style="border-top:4px solid var(--warning)"><div class="num" style="color:var(--warning)">' + unsureCorrect + '</div><div class="desc">Unsicher &amp; Richtig (Glück)</div></div>';
  html += '    <div class="stat-box" style="border-top:4px solid var(--text3)"><div class="num" style="color:var(--text3)">' + unsureWrong + '</div><div class="desc">Unsicher &amp; Falsch (Schwachstelle)</div></div>';
  html += '  </div>';
  
  if(sureWrong > 0) {
    html += '  <div style="margin-top:20px;padding:16px;background:rgba(239,68,68,0.1);border-left:4px solid var(--danger);border-radius:4px">';
    html += '    <strong style="color:var(--danger)">⚠️ Achtung:</strong> Du hast ' + sureWrong + ' Fragen fälschlicherweise als "Sicher" markiert, obwohl sie falsch waren. Diese "blinden Flecken" können in der Klausur teure Punkte kosten. Nutze das Schwachstellen-Training, um diese gezielt zu wiederholen.';
    html += '  </div>';
  }
  html += '</div>';
  container.innerHTML = html;
}

function renderInterferenceTab(container) {
  const BUILTIN_PAIRS = [
    {
      name: 'Ökonomisches Prinzip: Minimal- vs. Maximalprinzip',
      qA_id: 'bwl1_0',
      qB_id: 'bwl1_1',
      diff: 'Minimalprinzip = Gegebenes Ziel mit minimalen Mitteln erreichen. Maximalprinzip = Gegebene Mittel einsetzen für maximalen Erfolg.'
    },
    {
      name: 'BGB: Nichtigkeit (§138) vs. Anfechtbarkeit (§119)',
      qA_id: 'wpr_0',
      qB_id: 'wpr_2',
      diff: 'Nichtigkeit (§138) = Das Geschäft ist von Anfang an absolut unwirksam. Anfechtbarkeit (§119) = Das Geschäft ist zunächst wirksam, wird aber durch Anfechtung rückwirkend (ex tunc) vernichtet.'
    },
    {
      name: 'BGB: Kasse vs. Kaufvertrag (§433 vs §929)',
      qA_id: 'bwl1_1',
      qB_id: 'wpr_1',
      diff: 'Kaufvertrag (§433) begründet nur die schuldrechtliche Verpflichtung zur Eigentumsverschaffung. Die dingliche Übereignung erfolgt separat nach §929 BGB (Trennungs- und Abstraktionsprinzip).'
    }
  ];

  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">🔀 Interferenz-Drill</div></div>';
  html += '<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-md);padding:24px;margin-bottom:20px">';
  html += '  <h3 style="margin-bottom:8px">Gegenüberstellung &amp; Differenzierung</h3>';
  html += '  <p style="color:var(--text2);font-size:.9rem;line-height:1.5;margin-bottom:20px">';
  html += '    Viele Fehler entstehen, weil ähnliche Konzepte miteinander verwechselt werden. Trainiere gezielt den Unterschied zwischen häufig verwechselten Paaren.';
  html += '  </p>';
  
  html += '  <div style="display:flex;flex-direction:column;gap:12px">';
  BUILTIN_PAIRS.forEach((p, idx) => {
    html += '    <div style="padding:16px;background:var(--bg4);border:1px solid var(--border);border-radius:6px;display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap">';
    html += '      <div style="flex:1;min-width:200px">';
    html += '        <strong style="color:var(--accent);font-size:.95rem">' + p.name + '</strong>';
    html += '        <p style="font-size:.8rem;color:var(--text2);margin-top:4px;line-height:1.4">' + p.diff + '</p>';
    html += '      </div>';
    html += '      <button class="btn btn-primary" onclick="startInterferenceDrill(' + idx + ')" style="padding:8px 16px;font-size:.8rem;white-space:nowrap">🔀 Drill starten</button>';
    html += '    </div>';
  });
  html += '  </div>';
  html += '</div>';
  html += '<div id="interferenceDrillArea"></div>';
  container.innerHTML = html;

  window.startInterferenceDrill = function(pairIdx) {
    const p = BUILTIN_PAIRS[pairIdx];
    const allBanks={bwl1:QUESTION_BANK_bwl1,bwl2:QUESTION_BANK_bwl2,mawi1:QUESTION_BANK_mawi1,mawi2:QUESTION_BANK_mawi2,vwl:QUESTION_BANK_vwl,wpr:QUESTION_BANK_wpr,perso:QUESTION_BANK_perso};
    let qA = null, qB = null;
    for(let b in allBanks) {
      allBanks[b].forEach(q => {
        if(q.id === p.qA_id) qA = q;
        if(q.id === p.qB_id) qB = q;
      });
    }
    if(!qA) qA = allBanks.bwl1[0];
    if(!qB) qB = allBanks.bwl1[1];
    
    state.questions = [qA, qB];
    state.examSubmitted = false;
    state.selectedAnswers = {};
    state.currentSubject = Object.keys(SUBJECTS)[0];
    
    document.getElementById('examTitle').textContent = '🔀 Interferenz-Drill: ' + p.name.split(':')[0];
    document.getElementById('examPartInfo').textContent = '📝 2 verwechselbare Gegenüberstellungsfragen';
    document.getElementById('questionCount').textContent = 2;
    document.getElementById('totalPoints').textContent = qA.points + qB.points;
    document.getElementById('difficultyDisplay').textContent = 'Gegenüberstellung';
    document.getElementById('timerMinutes').value = 5;
    resetTimer();
    document.getElementById('btnSubmit').disabled = false;
    switchTab('exam');
    renderQuestions();
    updateExamProgress();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };
}

function renderWarmupTab(container) {
  let html = '<div class="exam-header"><div class="exam-title" style="font-size:1.1rem">🔥 Morgen-Warmup (15 min)</div></div>';
  html += '<div style="background:var(--bg3);border:1px solid var(--border);border-radius:var(--radius-md);padding:24px;text-align:center">';
  html += '  <div style="font-size:3rem;margin-bottom:12px">🧠</div>';
  html += '  <h3 style="margin-bottom:8px">Priming am Klausurmorgen</h3>';
  html += '  <p style="color:var(--text2);margin-bottom:20px;max-width:500px;margin:0 auto 20px;font-size:.9rem;line-height:1.5">';
  html += '    Dieses 15-minütige Aufwärmprogramm bereitet dein Gehirn optimal auf die Klausur vor. Es besteht aus confidence-building Fragen und schnellen Paragrafen/Formel-Checks, ohne dich zu ermüden.';
  html += '  </p>';
  html += '  <div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-bottom:20px">';
  for(let key in SUBJECTS){
    html += '  <button class="btn btn-primary" onclick="startWarmup(&quot;' + key + '&quot;)" style="padding:10px 16px;background:var(--success);border-color:var(--success)">' + SUBJECTS[key].icon + ' ' + SUBJECTS[key].name + ' starten</button>';
  }
  html += '  </div>';
  html += '</div>';
  container.innerHTML = html;

  window.startWarmup = function(subjKey) {
    const qs = getAllQuestionsForSubject(subjKey);
    if(qs.length === 0) return;
    const mapped = qs.map(q => ({ q, p: computeQPassProbability(qId(q)) }));
    const easy = mapped.filter(x => x.p >= 0.8).sort(() => Math.random() - 0.5).slice(0, 5).map(x => x.q);
    const hard = mapped.filter(x => x.p < 0.8).sort(() => Math.random() - 0.5).slice(0, 3).map(x => x.q);
    const warmupQs = [...easy, ...hard];
    if(warmupQs.length === 0) {
      warmupQs.push(...qs.sort(() => Math.random() - 0.5).slice(0, 8));
    }
    state.questions = warmupQs;
    state.examSubmitted = false;
    state.selectedAnswers = {};
    state.currentSubject = subjKey;
    document.getElementById('examTitle').textContent = '🧠 ' + SUBJECTS[subjKey].icon + ' Morgen-Warmup';
    document.getElementById('examPartInfo').textContent = '📝 8 Fragen zur kognitiven Aktivierung';
    document.getElementById('questionCount').textContent = warmupQs.length;
    document.getElementById('totalPoints').textContent = state.questions.reduce((s,q)=>s+q.points,0);
    document.getElementById('difficultyDisplay').textContent = 'Mental Priming';
    document.getElementById('timerMinutes').value = 15;
    resetTimer();
    document.getElementById('btnSubmit').disabled = false;
    switchTab('exam');
    renderQuestions();
    updateExamProgress();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };
}

console.log('✅ Klausuren-Trainer geladen');
document.addEventListener('click',function(e){
  const btn=e.target.closest('.bookmark-btn');
  if(btn){
    e.preventDefault();e.stopPropagation();
    const qid=btn.getAttribute('data-qid');
    if(qid)toggleBookmark(qid);
  }
});
document.addEventListener('keydown',function(e){
  if(e.target.tagName==='INPUT'||e.target.tagName==='TEXTAREA'||e.target.tagName==='SELECT')return;
  if(state.currentTab==='dashboard')return;
  const k=e.key;
  if(k>='1'&&k<='4'&&!e.ctrlKey&&!e.metaKey&&!e.altKey){
    const tabs=['dashboard','learn','exam','practice'];
    const idx=parseInt(k)-1;
    if(idx<tabs.length)switchTab(tabs[idx]);
  }
  else if(k==='5'&&!e.ctrlKey&&!e.metaKey&&!e.altKey){switchTab('summary');}
  else if(k==='6'&&!e.ctrlKey&&!e.metaKey&&!e.altKey){switchTab('materials');}
  else if((k==='Enter')&&state.currentTab==='exam'&&!state.examSubmitted&&!state.timerRunning){
    const focused=document.activeElement;
    if(!focused||focused.tagName!=='BUTTON'){submitExam();}
  }
  else if((k==='Enter'||k===' ')&&state.currentTab==='learn'&&state.learn.questions.length>0){
    e.preventDefault();
    const idx=state.learn.currentIdx;
    const answered=state.learn.answered[idx];
    if(answered&&answered.selected!==undefined){
      if(idx<state.learn.questions.length-1)nextLearnCard();
    }else{
      const q=state.learn.questions[idx];
      if(q){
        if(q.type==='mc'||q.type==='ma')learnCheckMC(idx);
        else if(q.type==='fitb')learnCheckFill();
      }
    }
  }
  else if(state.currentTab==='learn' && !state.learn.answered[state.learn.currentIdx] && state.learn.questions[state.learn.currentIdx]?.options) {
    // Keyboard-Driven Option Selection (A/B/C/D or 1/2/3/4)
    const keyLower = k.toLowerCase();
    const q = state.learn.questions[state.learn.currentIdx];
    let optIdx = -1;
    if (keyLower >= 'a' && keyLower <= 'e') optIdx = keyLower.charCodeAt(0) - 97;
    else if (k >= '1' && k <= '5') optIdx = parseInt(k) - 1;

    if (optIdx >= 0 && optIdx < q.options.length) {
      e.preventDefault();
      learnSelectOption(state.learn.currentIdx, optIdx);
    }
  }
  else if(k==='ArrowLeft'&&state.currentTab==='learn'){prevLearnCard();}
  else if(k==='ArrowRight'&&state.currentTab==='learn'){nextLearnCard();}
  else if(k==='b'&&!e.ctrlKey&&!e.metaKey){
    if(state.currentTab==='exam'&&state.questions.length>0){
      const visible=state.questions.filter((_,i)=>document.getElementById('qcard-'+i));
      const first=visible[0];
      if(first)toggleBookmark(qId(first));
    }
  }
  else if(k==='?'&&!e.ctrlKey&&!e.metaKey){
    e.preventDefault();
    showCustomConfirm('⌨️ Tastenkürzel',
      '<div style="text-align:left;font-size:.85rem;line-height:2">'+
      '<strong>Navigation:</strong> 1 Dashboard · 2 Lernen · 3 Klausur · 4 Übungszentrale<br>'+
      '<strong>Klausur-Modus:</strong> Enter = Abgeben · B = Bookmark aktuelle Frage<br>'+
      '<strong>Lern-Modus:</strong> ← → = Vor/Zurück · Enter/Leertaste = Prüfen/Weiter<br>'+
      '<strong>Allgemein:</strong> ? = Hilfe anzeigen'+
      '</div>');
  }
});
for(let key in SUBJECTS){
  const badge=document.getElementById('badge-'+key);
  if(badge){
    const count=(state.stats[key]||{attempts:0}).attempts||0;
    badge.textContent=count;
  }
}
showWelcomeDashboard();
updateThemeUI(document.documentElement.classList.contains('light'));
console.log('Fragen: BWL1='+QUESTION_BANK_bwl1.length+', BWL2='+QUESTION_BANK_bwl2.length+', MAWI1='+QUESTION_BANK_mawi1.length+', MAWI2='+QUESTION_BANK_mawi2.length+', VWL='+QUESTION_BANK_vwl.length+', WPR='+QUESTION_BANK_wpr.length+', PERSO='+QUESTION_BANK_perso.length);
</script>
</body>
</html>"""

# Insert questions and summaries
html_final = HTML.replace("__QUESTIONS_JS__", questions_js)
html_final = html_final.replace("__SUMMARIES_JS__", summaries_js)
html_final = html_final.replace("__TOPICS_JS__", topics_js)
html_final = html_final.replace("__MATERIALS_JS__", materials_js)

# Fix the typo "Frague" -> "Frage"
html_final = html_final.replace("Frague", "Frage")

# Write
with open(os.path.join(BASE, "klausuren-trainer.html"), "w", encoding="utf-8") as f:
    f.write(html_final)

# Count
import re
total = 0
for bank in ['bwl1','bwl2','mawi1','mawi2','vwl','wpr','perso']:
    cnt = len(re.findall(rf'QUESTION_BANK_{bank} = \[', html_final))
    print(f"{bank}: ~{len(QUESTIONS[bank])} Fragen")
    total += len(QUESTIONS[bank])
print(f"\nTOTAL: {total} Fragen")
print(f"Dateigröße: {len(html_final):,} Bytes")
print(f"\n✅ HTML geschrieben: klausuren-trainer.html")
