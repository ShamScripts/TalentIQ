# Exploratory Data Analysis

The exploratory analysis was carried out in an executed notebook on the Gold layer and cross-checked against the SQL analytics. All rates below are snapshot proportions of recorded leavers within each group; the dashed line in each figure marks the overall rate of 16.1%. They describe associations in a fictional organisation, not causes.

## Department and role

Attrition differs more by role than by department (FIG_ROLE). Sales shows 20.6% against 13.8% in Research & Development, but the largest differences are between roles: Sales Representatives 39.8% and Laboratory Technicians 23.9%, against single digits for senior roles such as Managers and Research Directors.

![FIG_ROLE: Attrition rate by department and by job role](05_EDA/figures/01_attrition_department_role.png){width=6.3in}

## Tenure, job level and promotion

Attrition is concentrated early in the employee life cycle (FIG_TENURE). Employees with 0 to 1 years at the company show 34.9% attrition, falling steadily with tenure to 9.7% for 20 years or more. Job level 1 shows 26.3%, far above the other levels. Leavers' tenure is recorded at the point of exit, which partly explains the tenure pattern.

![FIG_TENURE: Attrition rate by years at the company, job level and years since last promotion](05_EDA/figures/02_tenure_level_promotion.png){width=6.3in}

## Pay

Leavers earn less: the median monthly income of leavers is 3,202 against 5,204 for those who stayed (dataset units). Pay relative to peers matters less than absolute pay: employees paid below 85% of the median for their role and level show 19.1% attrition, against about 15% for those paid at or above it (FIG_PAY).

![FIG_PAY: Monthly income distribution by outcome, and attrition by internal pay ratio](05_EDA/figures/03_pay.png){width=6.3in}

## Overtime and travel

Overtime is the strongest single signal in the data (FIG_OT): employees working overtime show 30.5% attrition against 10.4% for those who do not, about 2.9 times higher. Frequent business travel is also associated with higher attrition (24.9% against 8.0% for non-travellers).

![FIG_OT: Attrition rate by overtime and by business travel](05_EDA/figures/04_overtime_travel.png){width=6.3in}

## Employee experience

Low survey scores are associated with higher attrition across all five measures (FIG_EXP). Employees with the lowest work-life balance score show 31.3% attrition (n = 80). The satisfaction index (mean of job, environment and relationship satisfaction) averages 2.51 for leavers against 2.76 for stayers, and 61.3% of employees rate job satisfaction 3 or 4.

![FIG_EXP: Attrition rate by survey score (1 = lowest)](05_EDA/figures/05_experience.png){width=6.3in}

## Training participation

The dataset records only the number of training sessions attended last year (2.8 on average), not their outcomes. Participation shows a weak association with attrition (Spearman rho = -0.05) and no consistent pattern across session counts (FIG_TRAIN). Training effectiveness therefore cannot be measured from this data, which is addressed in Chapter 6.

![FIG_TRAIN: Attrition rate by training sessions attended last year](05_EDA/figures/06_training.png){width=5.2in}

## Correlations

Individually, numeric fields have weak linear correlations with attrition (FIG_CORR). The strongest are negative, for total working years, job level, years in the current role, monthly income and age (about -0.16 to -0.17), consistent with the early-career pattern above. Weak individual correlations are why the model combines many fields and why its results are reported as associations.

![FIG_CORR: Correlation of numeric fields with attrition](05_EDA/figures/07_correlations.png){width=5.2in}
