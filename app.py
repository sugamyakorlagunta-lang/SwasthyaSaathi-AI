from flask import Flask, request, render_template_string
from pathlib import Path
from datetime import date, datetime
import csv
import json
import re

app = Flask(__name__)
ROOT = Path(__file__).parent
DATA = ROOT / "data"

with open(DATA / "protocols.json", encoding="utf-8") as f:
    PROTOCOLS = json.load(f)

# DEMO ONLY: These phrase rules are illustrative, not a complete clinical triage system.
# Replace and validate them with qualified healthcare professionals and approved protocols.
DANGER_RULES = [
    ("pregnancy bleeding", ["bleeding during pregnancy", "pregnancy bleeding", "pregnant woman bleeding",
                            "గర్భిణి రక్తస్రావం", "pregnancy lo bleeding"]),
    ("breathing difficulty", ["difficulty breathing", "trouble breathing", "cannot breathe",
                              "శ్వాస తీసుకోవడంలో ఇబ్బంది"]),
    ("unconsciousness", ["unconscious", "not responding", "పలకడం లేదు"]),
    ("convulsions", ["convulsion", "seizure", "fits", "మూర్ఛ"]),
    ("severe chest pain", ["severe chest pain", "chest pain"]),
]

PAGE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>SwasthyaSaathi AI – Demo</title>
<style>
body{font-family:Arial,sans-serif;background:#f4f7f8;margin:0;color:#1f2937}
header{background:#145b52;color:white;padding:22px}
main{max-width:900px;margin:22px auto;padding:0 14px}
.card{background:white;border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 2px 10px #0001}
textarea,input{width:100%;box-sizing:border-box;padding:11px;border:1px solid #ccd5d8;border-radius:7px;margin:8px 0 12px}
button{background:#145b52;color:white;border:0;padding:11px 18px;border-radius:7px;cursor:pointer}
nav a{color:white;margin-right:18px}
.alert{background:#fff0e8;border-left:5px solid #bd4b18;padding:13px}
.ok{background:#eaf5ef;border-left:5px solid #23804b;padding:13px}
small{color:#52616b}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:9px;border-bottom:1px solid #e5e7eb}
</style></head>
<body>
<header><h1>SwasthyaSaathi AI</h1>
<p>Offline-first frontline health-worker companion — basic demonstration</p>
<nav><a href="/">Ask a question</a><a href="/visits">Visit planner</a></nav></header>
<main>
<div class="card"><strong>Important demo limitation</strong><p>This prototype is for software demonstration only. Its sample content is not medical guidance, its danger phrases are incomplete, and it must not be used to make clinical decisions. In a real deployment, use approved local health protocols and have qualified professionals validate every rule.</p></div>
{% if mode == 'ask' %}
<div class="card"><h2>Protocol assistant</h2>
<form method="post" action="/ask">
<label for="question">Enter a health-worker question</label>
<textarea id="question" name="question" rows="3" placeholder="Example: What should I check before a scheduled follow-up visit?" required>{{ question or '' }}</textarea>
<button type="submit">Check question</button></form>
{% if result %}
<div class="{{ 'alert' if result.emergency else 'ok' }}">
<h3>{{ 'Escalation rule matched' if result.emergency else 'Relevant demo protocol section' }}</h3>
<p>{{ result.answer }}</p>
{% if result.source %}<small>Source: {{ result.source }}</small>{% endif %}
</div>
{% endif %}
</div>
{% endif %}
{% if mode == 'visits' %}
<div class="card"><h2>Prioritised household visit list</h2>
<p>Demo ordering: overdue follow-ups first, then upcoming follow-ups.</p>
<table><tr><th>Family ID</th><th>Village</th><th>Follow-up</th><th>Due date</th><th>Status</th></tr>
{% for item in visits %}
<tr><td>{{ item.family_id }}</td><td>{{ item.village }}</td><td>{{ item.follow_up }}</td><td>{{ item.due_date }}</td><td>{{ item.status }}</td></tr>
{% endfor %}</table>
</div>
{% endif %}
</main></body></html>
"""

def detect_danger(question):
    q = re.sub(r"\s+", " ", question.lower()).strip()
    for label, phrases in DANGER_RULES:
        if any(p.lower() in q for p in phrases):
            return label
    return None

def retrieve_protocol(question):
    words = set(re.findall(r"[a-zA-Z]{3,}", question.lower()))
    best, best_score = None, 0
    for item in PROTOCOLS:
        searchable = (item["title"] + " " + " ".join(item["keywords"])).lower()
        tokens = set(re.findall(r"[a-zA-Z]{3,}", searchable))
        score = len(words & tokens)
        if score > best_score:
            best, best_score = item, score
    return best if best_score > 0 else None

@app.route("/")
def home():
    return render_template_string(PAGE, mode="ask", question="", result=None)

@app.route("/ask", methods=["POST"])
def ask():
    question = request.form.get("question", "").strip()
    danger = detect_danger(question)
    if danger:
        result = {
            "emergency": True,
            "answer": ("The demo escalation rule matched: " + danger + ". "
                       "Do not rely on this app for assessment. Follow your organisation's "
                       "approved emergency/referral protocol and contact the designated "
                       "healthcare professional or emergency service immediately."),
            "source": "Demo rule set (must be clinically validated)"
        }
    else:
        item = retrieve_protocol(question)
        if item:
            result = {
                "emergency": False,
                "answer": item["demo_response"],
                "source": item["source"]
            }
        else:
            result = {
                "emergency": False,
                "answer": ("No matching section was found in the local demo corpus. "
                           "Do not guess. Check the approved protocol or ask your supervisor."),
                "source": "No source found"
            }
    return render_template_string(PAGE, mode="ask", question=question, result=result)

@app.route("/visits")
def visits():
    today = date.today()
    rows = []
    with open(DATA / "households.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            due = datetime.strptime(row["due_date"], "%Y-%m-%d").date()
            status = "Overdue" if due < today else ("Due today" if due == today else "Upcoming")
            row["status"] = status
            row["_sort"] = (0 if due < today else 1, due)
            rows.append(row)
    rows.sort(key=lambda x: x["_sort"])
    return render_template_string(PAGE, mode="visits", visits=rows)

if __name__ == "__main__":
    # Local-only server; no internet connection is needed after Flask is installed.
    app.run(host="127.0.0.1", port=5000, debug=False)
