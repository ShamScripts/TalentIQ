# Power BI dashboard files

| Format | Location |
|---|---|
| PBIX file | {PBIX_LINE} |
| PBIP project (canonical) | `02_TalentIQ_Source_Code/07_PowerBI/TalentIQ/TalentIQ.pbip`, with `TalentIQ.Report/` and `TalentIQ.SemanticModel/` beside it |
| PBIP project (verified Desktop save) | `02_TalentIQ_Source_Code/07_PowerBI/TalentIQ/TalentIQ_verified.pbip`, with `TalentIQ_verified.Report/` and `TalentIQ_verified.SemanticModel/`; the six-page PDF in `exports/` was exported from this save |
| Verified PDF export | `exports/TalentIQ_report_verified.pdf` (page images `exports/page-01.png` to `page-06.png`) |

The PBIP projects are kept once, inside the source code, beside the Gold data they read. Both projects have the same pages, visuals, theme and model; only report metadata (format version, active page) differs.

`verification.json` records the reconciliation: 11/11 dashboard values and 2/2 slicer checks match SQL. Opening instructions: the root `README.md` (section 7) and `POWERBI_GUIDE.pdf`.
