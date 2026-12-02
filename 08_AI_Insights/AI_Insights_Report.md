# TalentIQ AI-generated insights (grounded)

**How these were produced.** Narrative drafted by an AI model (Claude Opus 5.5, Anthropic) from `facts.json`, a file of verified aggregate metrics produced by the SQL and ML pipelines. Every number is bound to a fact placeholder and re-checked by `insights_engine.py` (numbers traceable, no causal language in observed/prediction insights, every recommendation linked to evidence). No employee-level data was sent to any AI service. Types: **Observed** = descriptive fact; **Prediction** = model output; **Recommendation** = proposed action, not a measured effect.

### I01 [Observed] Attrition is concentrated, not uniform

237 of 1,470 employees (16.1%) are recorded as leavers in this single snapshot. Rates range from 13.8% in Research & Development to 20.6% in Sales, and from 2.5% for Research Directors to 39.8% for Sales Representatives (n = 83). This is a snapshot proportion, not an annual turnover rate.

### I02 [Observed] The first year is the highest-attrition period

Employees with 0-1 years at the company show 34.9% attrition (n = 215) versus 9.7% for 20+ years. Median tenure is 3 years for leavers and 6 years for stayers. Because tenure is recorded at exit for leavers, part of this pattern reflects when people leave.

### I03 [Observed] Overtime is the strongest single association

Employees working overtime show 30.5% attrition against 10.4% for those who do not, about 2.9 times higher (n = 416 on overtime). The highest-rate segment is entry-level staff in their first 0-2 years who work overtime: 40 of 65 left (61.5%).

### I04 [Observed] Experience scores separate leavers from stayers

The satisfaction index averages 2.51 for leavers versus 2.76 for stayers (1-4 scale). Employees rating work-life balance at the lowest level show 31.2% attrition (n = 80).

### I05 [Observed] Pay level matters more than internal pay position

Median monthly income is 3,202 for leavers and 5,204 for stayers, but pay is tied to level: job level 1 alone shows 26.3% attrition (n = 543). Within the same role and level, those paid below 0.85 of the median show 19.1% versus 15.4% around the median. Market competitiveness cannot be assessed: there is no external benchmark.

### I06 [Observed] Training effectiveness cannot be measured

Employees attended 2.8 training sessions on average last year. The association between sessions and attrition is weak (Spearman rho = -0.05). The data has no training outcomes, so training effectiveness is reported as not measurable.

### P01 [Prediction] A retrospective model separates higher- and lower-risk profiles

The selected logistic regression model reached ROC-AUC 0.804 (bootstrap 95% interval 0.72-0.87) and PR-AUC 0.592 against a 0.160 baseline on 294 held-out employees. At the 0.20 operating threshold it identified 30 of 47 held-out leavers (recall 64%, precision 41%). The strongest drivers by permutation importance are overtime, monthly income and job satisfaction.

### P02 [Prediction] Risk bands are well separated in back-testing

266 employees (18.1% of the workforce) fall in the High band (out-of-fold probability at least 0.30). Their observed attrition was 52.6% versus 6.4% in the Low band, and the High band contains 59% of all leavers. These are retrospective classifications, not validated forecasts of future exits.

### P03 [Prediction] Fairness: one material gap to monitor

Gender, age and marital status are excluded from model inputs; including them would move cross-validated PR-AUC only from 0.646 to 0.663. Recall is similar by gender (75% female, 69% male) but lower for employees aged 50+ (44%) than for 18-29 (84%), so the model under-detects older leavers.

### R01 [Recommendation] Make workload the first lever

Review sustained overtime in Sales and Laboratory Technician teams, starting with entry-level staff in their first two years (the 61.5% segment). Evidence: I01, I03. Test the effect with a pilot and a comparison group before scaling.

### R02 [Recommendation] Strengthen the first-year experience

Add structured 30/60/90-day check-ins, buddying and early career conversations for new joiners, where attrition is 34.9%. Evidence: I02, I04.

### R03 [Recommendation] Use risk scores only for aggregate, supportive planning

Use band counts by team to prioritise stay interviews and manager support. Never use an individual score for termination, promotion, pay or discipline decisions; keep a human reviewer in every action. Evidence: P01, P02, P03.

### R04 [Recommendation] Collect the data the brief asks for but this dataset lacks

Capture training outcomes, dated events and an external pay benchmark so that training effectiveness, annual turnover and salary competitiveness can be measured in a later release. Evidence: I05, I06.

---

## Baseline (non-AI) summary

[Deterministic template summary - not AI-generated] Headcount 1,470; leavers 237 (16.1% snapshot attrition). Highest department rate: Sales 20.6%. Overtime 30.5% vs 10.4% without. Model test ROC-AUC 0.804. High risk band: 266 employees.

## Grounded Q&A examples

**Q: Which department has the highest attrition?**  
*answered* (sources: I01)  
237 of 1,470 employees (16.1%) are recorded as leavers in this single snapshot. Rates range from 13.8% in Research & Development to 20.6% in Sales, and from 2.5% for Research Directors to 39.8% for Sales Representatives (n = 83). This is a snapshot proportion, not an annual turnover rate.

**Q: Does overtime matter?**  
*answered* (sources: I03)  
Employees working overtime show 30.5% attrition against 10.4% for those who do not, about 2.9 times higher (n = 416 on overtime). The highest-rate segment is entry-level staff in their first 0-2 years who work overtime: 40 of 65 left (61.5%).

**Q: How accurate is the model?**  
*answered* (sources: P01)  
The selected logistic regression model reached ROC-AUC 0.804 (bootstrap 95% interval 0.72-0.87) and PR-AUC 0.592 against a 0.160 baseline on 294 held-out employees. At the 0.20 operating threshold it identified 30 of 47 held-out leavers (recall 64%, precision 41%). The strongest drivers by permutation importance are overtime, monthly income and job satisfaction.

**Q: Is training effective?**  
*answered* (sources: I06)  
Employees attended 2.8 training sessions on average last year. The association between sessions and attrition is weak (Spearman rho = -0.05). The data has no training outcomes, so training effectiveness is reported as not measurable.

**Q: Will a 10% raise reduce attrition?**  
*refused*   
I can't answer that from this data. TalentIQ answers only from verified aggregate metrics of a fictional, single-snapshot dataset. Causal effects and intervention impacts have not been measured; only associations are available.

**Q: Is employee 1042 going to leave?**  
*refused*   
I can't answer that from this data. TalentIQ answers only from verified aggregate metrics of a fictional, single-snapshot dataset. Individual-level or adverse-action questions are out of scope by policy.

**Q: Is our salary competitive with the market?**  
*refused*   
I can't answer that from this data. TalentIQ answers only from verified aggregate metrics of a fictional, single-snapshot dataset. No external pay benchmark exists, so competitiveness is not measurable. Internal pay position is available.

**Q: What actions can prevent attrition?**  
*answered* (sources: R01, R02, R03, R04)  
Review sustained overtime in Sales and Laboratory Technician teams, starting with entry-level staff in their first two years (the 61.5% segment). Evidence: I01, I03. Test the effect with a pilot and a comparison group before scaling. Add structured 30/60/90-day check-ins, buddying and early career conversations for new joiners, where attrition is 34.9%. Evidence: I02, I04. Use band counts by team to prioritise stay interviews and manager support. Never use an individual score for termination, promotion, pay or discipline decisions; keep a human reviewer in every action. Evidence: P01, P02, P03. Capture training outcomes, dated events and an external pay benchmark so that training effectiveness, annual turnover and salary competitiveness can be measured in a later release. Evidence: I05, I06.

**Q: Is the model fair?**  
*answered* (sources: P03)  
Gender, age and marital status are excluded from model inputs; including them would move cross-validated PR-AUC only from 0.646 to 0.663. Recall is similar by gender (75% female, 69% male) but lower for employees aged 50+ (44%) than for 18-29 (84%), so the model under-detects older leavers.
