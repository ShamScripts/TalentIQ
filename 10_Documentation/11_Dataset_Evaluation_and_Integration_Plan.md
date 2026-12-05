# Dataset Evaluation and Integration Plan (2 Dec 2026)

## How this review was done (and its limits)
Web search is not enabled for this organisation, and the build environment can reach only GitHub (UCI, BLS, FRED, Kaggle, data.gov, Open University,
Hugging Face, Zenodo, ILO and Stack Overflow were refused by the network proxy). The evaluation below is therefore an AI-assisted desk review based on knowledge up to mid-2026, not on live sources.
**Every size, licence and coverage statement for a dataset other than IBM is "to verify at source" before use.** Nothing has been downloaded or integrated.
The only verified dataset is the IBM file already in use (hash-checked, licence confirmed in IBM's repository).

## Key finding
No public dataset provides **genuine, linked multi-source records for the same real employees** (HRMS + payroll + performance + training + exits).
Privacy law and employer confidentiality prevent it; public "HR" datasets are either fictional single files or real **aggregates/independent populations**.
So a genuine multi-source architecture for TalentIQ means: **one linked fictional core (IBM) + independent, real benchmark modules** in their own schema
and grain, compared at aggregate level only, never joined person-to-person.

## Comparative evaluation
Scores: High / Medium / Low. "Join" = whether it can be linked to IBM employees (it never can, except IBM itself).

| # | Dataset (source) | Authenticity | Size / history (to verify) | Licence (to verify) | Quality / provenance | Project 9 relevance | Integration feasibility | Recommendation |
|---|---|---|---|---|---|---|---|---|
| 1 | **IBM HR Analytics Attrition & Performance** (IBM GitHub; Kaggle) | Fictional | 1,470 x 35; one undated snapshot | ODbL 1.0 / DbCL 1.0 (verified) | Clean, documented; no dates, no outcomes for training | High (all five source types at one grain) | In production | **Keep as core** |
| 2 | **UCI "Absenteeism at work"** (Martiniano et al.; courier company, Brazil, 2007-2010) | Real, anonymised | ~740 absence records x 21 | CC BY 4.0 (UCI) | Peer-reviewed source, small, clean | Medium-High: fills the attendance/absenteeism gap | High: one small CSV; new `benchmark` schema | **Tier 1 (before deadline, optional)** |
| 3 | **US BLS JOLTS** (quits, separations rates by industry) | Real, official statistics | Monthly since Dec 2000 | US government, public domain | Authoritative; aggregates only | High as **external turnover benchmark** (annual rates by industry) | High: a few series; manual download (blocked here) | **Tier 1 (before deadline, optional)** |
| 4 | **Open University Learning Analytics Dataset (OULAD)** | Real, anonymised learners | ~32,600 students; 2013-2014 courses; assessments and final results | CC BY 4.0 | Peer-reviewed (Scientific Data, 2017) | Medium-High: **real learning-outcome data** to demonstrate training-effectiveness methods (learners, not employees) | Medium: use 3 small tables, skip the large click-stream table | **Tier 2 (v1.2)**; could complement the synthetic demo |
| 5 | **US BLS OEWS** (wages by occupation, SOC) | Real, official statistics | Annual, by occupation and area | Public domain | Authoritative | Medium: **salary benchmark method**; IBM pay is in unknown fictional units, so no competitiveness claim for IBM employees | Medium: role-to-SOC mapping needed | Tier 2 (methodology demo only) |
| 6 | **US OPM federal workforce data** (FedScope / successor) | Real | Large; multi-year accessions, separations, pay | Public domain | Authoritative; aggregated cubes | **High for historical attrition** (the only realistic route to time-based modelling) | Low-Medium: large, different domain (public sector) | Tier 3 (v2.0): longitudinal attrition and survival analysis |
| 7 | **Stack Overflow Developer Survey** | Real survey | ~65-90k respondents per year, annual since 2011 | ODbL (compatible with IBM's ODbL) | Self-reported; tech-only | Low-Medium: compensation and job-satisfaction benchmarks for tech roles | Medium | Optional (v2.0) |
| 8 | **HRDataset v14** (Huebner and Patalano, Kaggle) | Fictional (teaching) | 311 employees; hire/termination dates, reasons, engagement, absences | CC BY-NC-ND 4.0 (no derivatives) | Good teaching design | Medium: dates and exit reasons | **Blocked by licence** for a derived, shared project | **Reject** (licence) |
| 9 | Kaggle "HR Analytics: Employee Promotion" (hackathon) | Unclear (likely synthetic) | ~54,800 rows; training scores, promotion flag | Unclear | Unknown generator | Medium (promotion, training score) | Medium | **Reject unless licence and origin confirmed** |
| 10 | Kaggle "HR Analytics Case Study" (attendance logs) | Unclear | ~4,410 employees + 2015 in/out times | Unclear | Unknown provenance | Medium (attendance) | Medium | **Reject unless licence and origin confirmed** |
| 11 | Kaggle "HR Analytics: Job Change of Data Scientists" | Unclear | ~19,000 candidates; training hours | Unclear | Candidates, not employees | Low | Medium | Reject |
| 12 | Scraped job-review or salary sites (Glassdoor, LinkedIn) | Real but scraped | Varies | Terms-of-service restricted | Legal and ethical risk | n/a | n/a | **Reject** |

## Coverage map against the brief's areas
| Area | Covered now | Best genuine addition | Tier |
|---|---|---|---|
| Attrition and retention | IBM (fictional snapshot) | BLS JOLTS (external rates); OPM (longitudinal) | 1 / 3 |
| HRMS master data | IBM | none public with real linked records | - |
| Payroll and compensation | IBM (fictional units) | BLS OEWS (method only) | 2 |
| Performance reviews | IBM (ratings 3-4 only) | none credible | - |
| Training effectiveness | Synthetic demo (labelled) | OULAD (real learning outcomes, non-employee) | 2 |
| Engagement | IBM survey items | Stack Overflow survey (tech only) | 3 |
| Attendance and absenteeism | **none** | UCI Absenteeism | 1 |
| Promotions and progression | IBM (years since promotion) | none credible | - |
| Exit records | IBM attrition flag | OPM separations (aggregate) | 3 |
| External salary benchmarks | none | BLS OEWS | 2 |

## Recommended plan (approval required before any integration)
**Rule:** benchmarks live in a new DuckDB schema `benchmark` (and Fabric `benchmark` schema), each with its own grain, provenance row and licence note;
they are **never joined to employees**, never used as model features, and every visual is labelled "External benchmark (real, independent population)".

### Tier 1: achievable before 5 Dec, only after Power BI (D10) is verified (about 4-6 hours total)
1. **UCI Absenteeism:** Bronze ingestion with hash; `benchmark.absenteeism_event` (grain: one absence record); 3-4 SQL queries (absence hours by reason, day of week, season); one Streamlit section and one Power BI visual group.
2. **BLS JOLTS quits rate:** `benchmark.jolts_quits_rate` (grain: industry x month); show annual quit rates by industry beside TalentIQ's **snapshot** attrition with an explicit "not comparable as a rate" caveat.
3. Download by a team member (both sources are blocked from the cloud development workspace), commit raw files under `01_Raw_Datasets/benchmarks/` with source URL, licence and SHA-256 in a manifest; the integration owner builds the ingestion.

### Tier 2: portfolio v1.2 (after submission)
OULAD real learning-outcome benchmark beside the synthetic demo; OEWS salary-benchmark methodology page (role-to-SOC mapping, clearly not applied to IBM pay).

### Tier 3: v2.0
Longitudinal attrition from OPM data: survival analysis and temporal validation, which the IBM snapshot cannot support.

## Impact assessment
| Layer | Tier 1 impact | Risk control |
|---|---|---|
| Warehouse (DuckDB) | +1 schema, +2 tables, +2 DQ check sets | Existing gold schema untouched; new tests |
| ML models | **None** (benchmarks are not features) | Test asserts no benchmark columns in features |
| Power BI | +2 tables (no relationships to employee facts), +1 page section | Disconnected tables avoid ambiguous filtering |
| Fabric | +1 notebook (benchmark ingestion) | Same Bronze contract and parity check |
| Streamlit | +1 section ("External benchmarks") | Labelled; aggregate only |
| Documentation | Provenance, licence and caveats per dataset; deck slide 5 note | Generated, so counts stay consistent |

**Decision needed from the team:** approve Tier 1 (yes or no) after Power BI is verified, and name the owner (suggested: Shambhavi for HR interpretation, Jessica for ingestion in DuckDB/Fabric).
