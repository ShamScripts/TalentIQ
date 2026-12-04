# AI Workforce Assistant: design and evaluation

## Architecture
question → **guardrails** → **planner** → **whitelisted read-only tools** → composer → **numeric validation** → answer + evidence.
- **Tools** (`src/talentiq/assistant.py`): `metric_by` (14 metrics × 12 dimensions, parameterised SQL, groups < 10 suppressed), `model_performance`,
  `drivers`, `fairness`, `training_demo` (labelled synthetic), `recommendations`. No free-form SQL; filters are bound parameters (injection test passes).
- **Planners:** the default **rule-based planner** (deterministic keyword and entity parsing; *not* generative AI) and an optional
  **LLM planner** (Anthropic Claude tool use) enabled only with `ANTHROPIC_API_KEY` and `TALENTIQ_USE_LLM=1`. Both use the same tools, guardrails and validation.
  The LLM planner is covered by mocked tests but **was not run live** (no key, no charges).
- **Guardrails:** refuse individual-level questions, adverse employment actions, causal or impact estimates, market-pay claims, and SQL text.
- **Validation:** any number in an answer that is not present in tool outputs causes the answer to be withheld.

## Evaluation (rule-based planner)
| Set | Questions | Original evaluation (first run, unseen by the planner) | Post-fix regression (same questions, re-run after fixes; no longer unseen) |
|---|---|---|---|
| Development bank (used to fix the planner) | 42 (31 answerable, 11 refusals) | 32/42 (development, not unseen) | 42/42 |
| Hold-out v1 (unseen paraphrases) | 15 | **8/15 (53%)** | 15/15 |
| Hold-out v2 (written after v1 fixes, run once) | 13 | **9/13 (69%)** | 13/13 |

Quote the **original** hold-out results (8/15, 9/13) as the generalisation measure. The post-fix results show the fixes work and nothing regressed; they are not evidence of generalisation, because the fixes were made after seeing those questions.

Value checks compare answers with independent SQL outputs (for example department attrition rates). Grounding rate after fixes: 100%.
**Honest reading:** a keyword planner generalises imperfectly (53-69% on unseen phrasing); failures are mostly mis-routing to a plain
attrition figure rather than fabrication, because numeric validation blocks invented numbers. The LLM planner is the intended path to better language coverage, under the same controls.

## Limitations
Single-turn only; English only; aggregate questions only; no memory of prior questions; rule coverage limited to listed synonyms.
