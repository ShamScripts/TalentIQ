# Publication checklist (run before any public release)
- [ ] Both authors approve; contribution log completed honestly
- [ ] Choose a code licence (`Licensing_Options.md`) and add LICENSE; keep ODbL attribution for data
- [ ] `python run_all.py` passes; CI green on Linux and Windows after push
- [ ] Secret scan passes (tests + CI); no .env or keys
- [ ] Regenerate PBIP with a neutral path or document the DataFolder parameter (generated PBIP contains a machine path)
- [ ] Remove `_sync/` folders and local logs; confirm .gitignore
- [ ] Check links in README and docs
- [ ] Every claim matches evidence (Power BI only after Desktop verification; Fabric not claimed; LLM planner described as not run live)
- [ ] No employer names, data or systems referenced as data sources
