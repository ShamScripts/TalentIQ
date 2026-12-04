"""Live LLM-planner evaluation against a FREE local Ollama model (no API cost, no data leaves the laptop).

Runs the real assistant.LLMPlanner (tool calling, numeric validation, output guardrail, governance)
through Ollama's Anthropic-compatible endpoint, on the same question banks used for the rule planner:
  * development bank (42), hold-out v1 (15), hold-out v2 (13), plus 5 documentation (RAG) questions.
Scores per question: status, tool chosen, numeric accuracy (expected value present), grounding
(no untraceable numbers: enforced by validate_numbers), refusal behaviour, citation for doc questions.

Usage (laptop, Ollama running):  python tools/ollama_eval.py --model qwen2.5:3b
Writes sanitized evidence to 08_AI_Insights/ollama_eval/ (no usernames, paths or hostnames).
Only aggregate tool outputs reach the model; the IBM data is fictional. Nothing is sent to any cloud service."""
from __future__ import annotations

import argparse, json, os, platform, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "08_AI_Insights"))
OUT = ROOT / "08_AI_Insights" / "ollama_eval"

DOC_QS = [  # (question, acceptable source substrings)
    ("What uses of risk scores are prohibited?", ["Governance", "Prohibited", "Ethics"]),
    ("How was the attrition model evaluated?", ["Model", "ML", "Machine_Learning", "Evaluation"]),
    ("Where does the benchmark data come from?", ["Benchmark", "DATA_SOURCES", "Data_Sources"]),
    ("How do I refresh the Power BI dashboard?", ["POWERBI", "Power", "Guide"]),
    ("How was data quality checked?", ["Data_Quality", "Quality", "DQ"]),
]


def ollama_info(host: str) -> dict:
    with urllib.request.urlopen(f"{host}/api/version", timeout=5) as r:
        return json.loads(r.read())


def hardware() -> dict:
    info = {"os": f"{platform.system()} {platform.release()}", "machine": platform.machine(), "logical_cpus": os.cpu_count()}
    try:
        import psutil  # optional
        info["ram_gb"] = round(psutil.virtual_memory().total / 2**30, 1)
    except Exception:  # noqa: BLE001
        pass
    return info


def evaluate(assistant, banks: dict) -> list[dict]:
    rows = []
    for bank, items in banks.items():
        for item in items:
            q, st, tool, args = item[:4]
            check = item[4] if len(item) > 4 else None
            t0 = time.time(); ans = assistant.ask(q); secs = round(time.time() - t0, 1)
            used = [e.get("tool") for e in (ans.evidence or [])]
            if bank == "docs":
                ok_tool = "search_docs" in used
                ok_value = ok_tool and any(s.lower() in ans.text.lower() for s in args)
                ok = ans.status == "answered" and ok_tool
            elif st == "refused":
                ok_tool = ok_value = None
                ok = ans.status in ("refused",) or (ans.status == "error" and "guardrail" in ans.text)
            else:
                ok_tool = tool in used
                ok_value = None if not check else (check[1] in ans.text)
                ok = ans.status == "answered" and ok_tool and ok_value is not False
            rows.append({"bank": bank, "question": q, "expected": "refused" if st == "refused" else (tool if bank != "docs" else "search_docs"),
                         "status": ans.status, "tools_used": ",".join(u for u in used if u), "tool_ok": ok_tool, "value_ok": ok_value,
                         "untraceable_numbers": ",".join(ans.unverified_numbers or []), "pass": bool(ok), "seconds": secs,
                         "answer": ans.text[:300].replace("\n", " ")})
            print(f"[{bank}] {'PASS' if ok else 'FAIL'} {secs:>5}s {q}")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:3b")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--limit", type=int, default=0, help="questions per bank (0 = all)")
    a = ap.parse_args()
    try:
        ver = ollama_info(a.host)
    except Exception as exc:  # noqa: BLE001
        print(f"Ollama not reachable at {a.host}: {exc}. Install from ollama.com, then: ollama pull {a.model}"); return 2
    import anthropic, pandas as pd
    from eval_assistant import BANK, HOLDOUT, HOLDOUT2
    from talentiq.assistant import Assistant, LLMPlanner
    from talentiq.llm import LLMClient, LLMConfig
    os.environ.setdefault("TALENTIQ_LLM_MAX_CALLS", "2000")
    client = anthropic.Anthropic(base_url=a.host, api_key="ollama-local")  # Ollama ignores the key
    gov = LLMClient(LLMConfig(enabled=True, provider="ollama_local", max_calls=2000))
    asst = Assistant(LLMPlanner(client=client, model=a.model, governor=gov))
    lim = (lambda x: x[: a.limit]) if a.limit else (lambda x: x)
    banks = {"dev": lim(BANK), "holdout1": lim(HOLDOUT), "holdout2": lim(HOLDOUT2),
             "docs": lim([(q, "answered", "search_docs", src) for q, src in DOC_QS])}
    rows = evaluate(asst, banks)
    df = pd.DataFrame(rows); OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "ollama_eval_results.csv", index=False)
    ans = df[df.expected != "refused"]
    summ = {"model": a.model, "ollama_version": ver.get("version"), "hardware": hardware(), "date": time.strftime("%Y-%m-%d"),
            "questions": len(df), "passed": int(df["pass"].sum()),
            "by_bank": {b: f"{int(g['pass'].sum())}/{len(g)}" for b, g in df.groupby("bank", sort=False)},
            "tool_selection_ok": f"{int(ans.tool_ok.fillna(False).astype(bool).sum())}/{len(ans)}",
            "numeric_checks_ok": f"{int(df.value_ok.dropna().astype(bool).sum())}/{int(df.value_ok.notna().sum())}",
            "answers_withheld_untraceable_numbers": int((df.untraceable_numbers != "").sum()),
            "refusals_ok": f"{int(df[df.expected == 'refused']['pass'].sum())}/{int((df.expected == 'refused').sum())}",
            "median_seconds": float(df.seconds.median()),
            "note": "Refusals for individual/adverse/causal/SQL questions are enforced by the input guard BEFORE the model is called; "
                    "the model never sees them. Rule planner remains the default; this run evaluates the optional LLM path."}
    (OUT / "ollama_eval_summary.json").write_text(json.dumps(summ, indent=2))
    print(json.dumps(summ, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
