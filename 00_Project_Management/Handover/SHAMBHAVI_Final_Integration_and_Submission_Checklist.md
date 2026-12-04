# Shambhavi: final integration and submission checklist

Deadline: **5 Dec 2026**. Tick each box; record evidence in `00_Project_Management/STATUS.md` or the tracker. The readiness gates (G01-G14) are in `TalentIQ_Compliance_Tracker.xlsx`, sheet `Submission_Readiness`.

## A. Today (3 Dec): unblock the team
- [ ] GitHub > Settings > Collaborators: invite Jessica and Siddhi (Write).
- [ ] Settings > Branches > add rule for `main`: require a pull request; require status checks `build-test (ubuntu-latest)` and `build-test (windows-latest)`; **require review from Code Owners** (`.github/CODEOWNERS` covers the frozen core); block force pushes.
- [ ] Send each teammate: their guide, their agent prompt (`AGENT_PROMPT_Jessica.md` / `AGENT_PROMPT_Siddhi.md`), `FINAL_HANDOVER.md`, `DEPENDENCIES_AND_LIMITATIONS.md` (all in `00_Project_Management/Handover/`, or the handover zip).
- [ ] Tell them: re-clone (history was rewritten 3 Dec), clone to `C:\TalentIQ`, J1 and S0 come first.
- [ ] Fabric: add Jessica as **Member** of workspace `TalentIQ` with her own account (Manage access). Share the workspace link privately, never in Git.
- [ ] Email the programme coordinators to confirm the three-member team (gate G10).
- [ ] Ask Siddhi for her professional background (deck and summary still say "to be confirmed").
- [ ] Optional: tag the frozen core from your laptop: `git fetch https://github.com/ShamScripts/TalentIQ.git main`, then `git tag -a v1.2.0-core FETCH_HEAD -m "Core freeze"`, then `git push https://github.com/ShamScripts/TalentIQ.git v1.2.0-core`.

## B. Reviewing each pull request
- [ ] CI green on both operating systems.
- [ ] Locally: `git fetch` ; `git switch <branch>` ; `python tools/check_frozen.py` shows `FROZEN: 0` (or the PR is an agreed bug fix).
- [ ] Files changed stay in the owner's area (Jessica: `07_PowerBI/`, `fabric/`; Siddhi: `app/`, `src/talentiq/{data,assistant,rag,llm,team}.py`, `rag/`, `mlops/`, `deploy/`, tests). Shared files have a reason in the PR.
- [ ] No `.pbix`, secrets, emails, workspace links or `C:\Users\<name>` paths (the CI privacy test helps, but read the diff).
- [ ] Every number traceable to SQL outputs or evaluation files; nothing marked "verified" without the verification output.
- [ ] No paid API calls or public deployment without the team's written approval.
- [ ] Merge with "Create a merge commit" (not squash: the team branches are long-lived). Teammates then run `git pull origin main` on their branch to stay current.

## C. After Jessica's J1 is merged (critical path)
- [ ] `07_PowerBI/verification.json` says `"status": "verified"`; `07_PowerBI/exports/page-*.png` and the PDF are in `main`.
- [ ] Receive the `.pbix` privately; save it locally as `07_PowerBI/TalentIQ.pbix` (Git ignores it).
- [ ] Regenerate the deck and executive summary (either ask Claude, or on any laptop with Node.js: `npm install` once, then `npm run deck` and `npm run summary`; the theme helper is now vendored in the repo). Both pick up the Power BI screenshots and reconciled status automatically. Convert the summary .docx to PDF in Word (Save as PDF) if regenerating on a laptop. Check: deck 15-20 slides, summary exactly 2 pages, no "pending" Power BI text.
- [ ] If Siddhi's background arrived: update `00_Project_Management/team.json` in the same regeneration.
- [ ] `python tools/build_submission.py` prints no `NOT READY` line.

## D. Final checks (4-5 Dec)
- [ ] Fresh clone on your laptop: `python run_all.py` ends with `ALL STEPS OK`; then `python tools/check_frozen.py --restore`.
- [ ] `Submission_Readiness` sheet: G01-G13 Verified (G14 licence is optional). `Mandatory_Compliance`: 13/13 deliverables Verified.
- [ ] Siddhi's S0 evidence merged (G09).
- [ ] Contribution register: every member has completed their own rows; nobody fills in another member's rows (G11).
- [ ] Rehearsal with `11_Presentation/Speaker_Script_and_Viva.md`; confirm the provisional presenter split (6/6/6 slides plus shared) (G12).
- [ ] Open `12_Final_Submission/TalentIQ_Submission.zip` and check every deliverable is inside and opens.
- [ ] Submit through the programme's official channel; keep the confirmation.
- [ ] Tag the submitted commit from your laptop: `git tag -a v1.2.0 <commit> -m "Submitted version"`; `git push https://github.com/ShamScripts/TalentIQ.git v1.2.0`; confirm the tag CI run is green (G13).

## E. After submission (portfolio)
- [ ] Agree a code licence with the team and add `LICENSE` (see `13_Portfolio/Licensing_Options.md`).
- [ ] Merge bonus PRs (Fabric, app, RAG, MLOps) only with CI green; update README status lines.
- [ ] Optional: ask GitHub Support to purge pre-sanitization commits (`DEPENDENCIES_AND_LIMITATIONS.md` U10).

## Never
- Push from a clone made before 3 Dec, commit raw benchmark downloads or `.pbix`, or force-push `main` once teammates are working.
- Mark a review or contribution as done on someone else's behalf.
