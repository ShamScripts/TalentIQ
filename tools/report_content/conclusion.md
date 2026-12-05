# Conclusion

TalentIQ meets the objectives of Project Brief 9 with one governed platform rather than a collection of separate artefacts. All thirteen mandatory deliverables were produced, and the platform extends the brief with a web application, a guarded workforce assistant, external labour-market context, continuous integration on two operating systems and a Microsoft Fabric implementation of the core pipeline.

**Which employees are likely to leave?** At segment level, early-tenure and entry-level employees, particularly those working sustained overtime, and Sales Representatives and Laboratory Technicians. The model identifies a High risk band holding 18.1% of employees and 59% of leavers, with performance that is honestly bounded: ROC-AUC 0.804 on a held-out test set used once, with the uncertainty and the lower recall for older employees stated alongside it.

**What actions can prevent it?** The evidence points to workload, the first-year experience and career progression in specific roles. Because the data is a single fictional snapshot, these are hypotheses to test with comparison groups, not proven interventions; the roadmap in Chapter 10 sets out how a real deployment would measure their effect.

The project's main lessons are methodological. Separating fictional, synthetic and real data kept every claim traceable. Treating data quality as a gate, choosing the threshold on development data only and testing once made the model results trustworthy. Reconciling the dashboard, the application and the report to one warehouse made the numbers consistent everywhere. And framing risk scores as prompts for supportive conversations, never for decisions about individuals, kept the platform aligned with its purpose.

**Limitations and future work.** The analysis rests on one undated snapshot of fictional data, so annual turnover, trends and causal effects cannot be measured, and training outcomes are not observed. The next version would use dated employment events, observed training outcomes and an external pay benchmark, add temporal validation of the model, and evaluate recommended actions through controlled pilots.
