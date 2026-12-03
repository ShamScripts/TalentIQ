# Validation guide: Shambhavi Jha

**Assigned components:** HR domain review, governance, recommendations, training demo labelling, assistant safeguards.

**Before you start:** Complete `10_Documentation/Windows_Setup_and_Run_Guide.md` steps 1-4 first (virtual environment, install, `python run_all.py`).

## 1. Problem statement and KPIs

**Files to inspect:** `10_Documentation/01_Problem_Statement.md`; `Official Techoholic capstone brief, Project 9 (p. 9; programme document kept locally, not in the public repo)`

**Commands (PowerShell, repository root, venv active):**
```powershell
(read) compare the scope table with the brief's Project 9 tasks and KPIs
```

**Expected results:**
- Four KPIs present: attrition rate 16.1%, satisfaction 2.72/4, retention risk 18.1% High, training effectiveness 'not measurable (observed)' + synthetic demo

**Questions you should be able to answer:**
- Why is 16.1% not an annual turnover rate?
- Why is training effectiveness not claimed from observed data?

## 2. Findings and recommendations

**Files to inspect:** `08_AI_Insights/AI_Insights_Report.md`; `10_Documentation/05_Business_Recommendations_and_Roadmap.md`

**Commands (PowerShell, repository root, venv active):**
```powershell
python 08_AI_Insights/insights_engine.py
```

**Expected results:**
- Prints 'insights: 13 validated OK'
- Every recommendation cites insight IDs

**Questions you should be able to answer:**
- Which findings are associations rather than causes, and how would you test an action?
- Are the recommendations realistic for an HR team?

## 3. Governance and model card

**Files to inspect:** `09_Governance/Governance_Framework.md`; `09_Governance/Model_Card.md`

**Commands (PowerShell, repository root, venv active):**
```powershell
(read)
```

**Expected results:**
- Prohibited uses listed; protected attributes excluded from inputs; age 50+ gap disclosed

**Questions you should be able to answer:**
- Who decides an action when a score is High?
- What must happen before using this on real employees?

## 4. Synthetic training demo

**Files to inspect:** `10_Documentation/06_Training_Effectiveness_Demo.md`; `04_SQL_Analytics/output/q17_training_demo_dq.csv`

**Commands (PowerShell, repository root, venv active):**
```powershell
python tools/run_sql.py --file 04_SQL_Analytics/07_training_demo.sql
```

**Expected results:**
- 7 checks with failed_records 0; completion 85.5%, pass rate 42.0%, gain 8.6 pts; every output labelled SYNTHETIC

**Questions you should be able to answer:**
- Why is the synthetic data never used by the attrition model?
- How would real LMS data replace it?

## 5. Assistant safeguards

**Files to inspect:** `src/talentiq/assistant.py (REFUSALS section)`; `08_AI_Insights/assistant_eval_summary.json`

**Commands (PowerShell, repository root, venv active):**
```powershell
streamlit run app/TalentIQ.py   (open AI Workforce Assistant)
```

**Expected results:**
- 'Is employee 1042 going to leave?' and 'Will a 10% raise reduce attrition?' are refused; 'Which department has the highest attrition?' answers Sales 20.63% with evidence

**Questions you should be able to answer:**
- Why report the hold-out results (8/15 (53%), 9/13 (69%)) instead of only 42/42?

## Evidence to record

Record in `00_Project_Management/Contribution_Register.xlsx`: in the row for each workstream you checked, set 'Validated by <your name>' to Done (or Issues found) and add the date and evidence (command output saved to `00_Project_Management/evidence/<your-first-name>/`, a screenshot, or a short note). Never mark a row you did not personally check.

## Relevant viva questions

- Why did you choose attrition, a commonly explored topic?
- How does TalentIQ support employees rather than just predict exits?
- What would you tell a CHRO who wants to use individual risk scores?
- How do you handle the age 50+ recall gap?

Full viva bank: `11_Presentation/Speaker_Script_and_Viva.md`.
