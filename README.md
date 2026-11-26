# SwasthyaSaathi AI – Basic Hackathon Prototype

## What works
- Local question form
- Rule-based phrase matching runs before protocol retrieval
- Local JSON protocol lookup with source label
- Local CSV household visit list, sorted with overdue items first
- Runs on your own computer at `127.0.0.1:5000`

## Important
This is a software demonstration, not a clinical tool. The included protocol entries and danger phrases are placeholders and incomplete. Do not use them for patient care. Before a real demonstration with health workers, replace the sample entries with approved source material and have qualified healthcare professionals review all escalation rules and outputs. Never claim 100% danger-sign detection based only on this small demo list.

## Run in VS Code (Windows)
1. Install Python.
2. Open this folder in VS Code.
3. Open Terminal > New Terminal.
4. Run:
   ```bash
   py -m pip install -r requirements.txt
   ```
5. Start the app:
   ```bash
   py app.py
   ```
6. Open a browser and visit: `http://127.0.0.1:5000`

After Flask is installed, the app itself runs locally and does not call an online AI API.

## Try the demo
- Ask: `How do I check a child immunisation follow-up?`
- Ask: `How should I record an antenatal follow-up visit?`
- Ask: `A pregnant woman has bleeding` to see the illustrative escalation rule.
- Open **Visit planner** to see overdue and upcoming sample records.

## Customize
- Add reviewed protocol entries to `data/protocols.json`.
- Replace the synthetic rows in `data/households.csv` with synthetic demo records only.
- Extend and test the rules in `DANGER_RULES` in `app.py` with qualified clinical oversight.
