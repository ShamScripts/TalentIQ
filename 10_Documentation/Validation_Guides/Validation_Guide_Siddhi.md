# Validation guide: Siddhi Mishra

**Assigned components:** Machine learning validation, fairness, application and assistant testing, independent Windows build (provisional).

> Siddhi Mishra's professional background is pending; this allocation is provisional and can be swapped with a teammate.

**Before you start:** Complete `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4 first (virtual environment, install, `python run_all.py`).

## 1. Independent Windows build

**Files to inspect:** `10_Documentation/Windows_Setup_and_Run_Guide.md`

**Commands (PowerShell, repository root, venv active):**
```powershell
Fresh clone or copy into a new folder, then follow steps 1-6
```

**Expected results:**
- 'ALL STEPS OK' at the end of run_all.py; pytest shows all tests passed

**Questions you should be able to answer:**
- Which step failed first, if any, and what was the message?

## 2. ML notebook

**Files to inspect:** `06_Machine_Learning/03_ml_attrition_model.ipynb`; `10_Documentation/04_ML_Evaluation_Report.md`; `06_Machine_Learning/ml_metrics.json`

**Commands (PowerShell, repository root, venv active):**
```powershell
(open the executed notebook in VS Code or Jupyter)
```

**Expected results:**
- Selected model: logistic regression; test ROC-AUC 0.804, PR-AUC 0.592 (baseline 0.160); threshold 0.20 chosen on OOF development data

**Questions you should be able to answer:**
- Where exactly is the train/test split, and what happens before it?
- Why PR-AUC rather than accuracy?
- What are out-of-fold scores?

## 3. Fairness investigation

**Files to inspect:** `06_Machine_Learning/04_fairness_investigation.ipynb`; `06_Machine_Learning/fairness_audit_oof.csv`

**Commands (PowerShell, repository root, venv active):**
```powershell
(read)
```

**Expected results:**
- Recall 44% for 50+ vs 84% for 18-29; 50+ leavers have longer tenure, higher level and pay

**Questions you should be able to answer:**
- Why not add age to the model or use age-specific thresholds?

## 4. Application

**Files to inspect:** `app/talentiq_ui.py`; `10_Documentation/09_Application_Guide.md`; `tests/test_app.py`

**Commands (PowerShell, repository root, venv active):**
```powershell
streamlit run app/TalentIQ.py
python -m pytest -q tests/test_app.py
```

**Expected results:**
- All 8 pages load; filter Department = Sales changes headcount to 446; CSV downloads work; tests pass

**Questions you should be able to answer:**
- Where does each KPI come from (which function/SQL)?
- Why are groups under 10 employees suppressed?

## 5. Assistant question bank

**Files to inspect:** `08_AI_Insights/eval_assistant.py`; `08_AI_Insights/assistant_eval_results.csv`

**Commands (PowerShell, repository root, venv active):**
```powershell
python 08_AI_Insights/eval_assistant.py
```

**Expected results:**
- passed 42/42; hold-out results as recorded

**Questions you should be able to answer:**
- Try 5 new questions of your own; record which were answered correctly, refused, or mis-routed.

## Evidence to record

Record in `00_Project_Management/Contribution_Register.xlsx`: in the row for each workstream you checked, set 'Validated by <your name>' to Done (or Issues found) and add the date and evidence (command output saved to `00_Project_Management/evidence/<your-first-name>/`, a screenshot, or a short note). Never mark a row you did not personally check.

## Relevant viva questions

- How did you prevent data leakage?
- Is the model's output a prediction of the future?
- How was the threshold chosen?
- How does the assistant prevent fabricated numbers?

Full viva bank: `11_Presentation/Speaker_Script_and_Viva.md`.
