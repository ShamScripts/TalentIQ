"""RAG STARTER (retrieval only): search TalentIQ's own documentation and return cited passages.

Status: starter infrastructure for Siddhi Mishra to extend. What exists and is tested:
  * corpus loader over the project's Markdown reports (no employee-level data is ever indexed),
  * heading-aware chunking with source path + heading citations,
  * a local TF-IDF retriever (scikit-learn; no API key, no network),
  * an extractive answer that only quotes retrieved passages (no generation),
  * a retrieval evaluation (recall@k against expected source files).
Not implemented (handover tasks): dense embeddings, re-ranking, LLM answer synthesis via talentiq.llm with citation checking,
wiring a `search_docs` tool into the assistant, evaluation of answer faithfulness.

CLI:  python -m talentiq.rag build   |   python -m talentiq.rag ask "How was the threshold chosen?"   |   python -m talentiq.rag eval
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .config import ROOT

INDEX = ROOT / "rag/index.joblib"
CORPUS_GLOBS = ["README.md", "10_Documentation/*.md", "09_Governance/*.md", "08_AI_Insights/AI_Insights_Report.md", "07_PowerBI/POWERBI_GUIDE.md"]
MAX_CHARS = 900


@dataclass
class Chunk:
    source: str
    heading: str
    text: str

    def cite(self) -> str:
        return f"{self.source} > {self.heading}"


def load_corpus() -> list[Chunk]:
    chunks: list[Chunk] = []
    for pattern in CORPUS_GLOBS:
        for p in sorted(ROOT.glob(pattern)):
            text = p.read_text(encoding="utf-8")
            heading, buf = p.stem, []

            def flush():
                body = "\n".join(buf).strip()
                for i in range(0, len(body), MAX_CHARS):
                    part = body[i:i + MAX_CHARS].strip()
                    if len(part) > 40:
                        chunks.append(Chunk(str(p.relative_to(ROOT)).replace("\\", "/"), heading, part))

            for line in text.splitlines():
                if re.match(r"^#{1,4} ", line):
                    flush(); buf = []; heading = line.lstrip("#").strip()
                else:
                    buf.append(line)
            flush()
    return chunks


def build() -> dict:
    chunks = load_corpus()
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True, stop_words="english")
    mat = vec.fit_transform([f"{c.heading} {c.text}" for c in chunks])
    INDEX.parent.mkdir(exist_ok=True)
    joblib.dump({"chunks": chunks, "vectorizer": vec, "matrix": mat}, INDEX)
    return {"chunks": len(chunks), "sources": len({c.source for c in chunks})}


def _load():
    if not INDEX.exists():
        build()
    return joblib.load(INDEX)


def retrieve(query: str, k: int = 3) -> list[tuple[Chunk, float]]:
    idx = _load()
    sims = cosine_similarity(idx["vectorizer"].transform([query]), idx["matrix"]).ravel()
    order = sims.argsort()[::-1][:k]
    return [(idx["chunks"][i], float(sims[i])) for i in order if sims[i] > 0]


def answer(query: str, k: int = 3, min_score: float = 0.08) -> dict:
    """Extractive, citation-only answer. Refuses when retrieval confidence is low."""
    hits = [(c, s) for c, s in retrieve(query, k) if s >= min_score]
    if not hits:
        return {"status": "no_evidence", "answer": "No sufficiently relevant passage found in the project documentation.", "citations": []}
    passages = [f"[{i + 1}] {c.text[:400].strip()}" for i, (c, _) in enumerate(hits)]
    return {"status": "retrieved", "answer": "\n\n".join(passages), "citations": [{"n": i + 1, "source": c.cite(), "score": round(s, 3)} for i, (c, s) in enumerate(hits)]}


EVAL = [  # (question, expected source file) - extend this set as the corpus grows
    ("How was the decision threshold chosen?", "10_Documentation/04_ML_Evaluation_Report.md"),
    ("Why is training effectiveness synthetic?", "10_Documentation/06_Training_Effectiveness_Demo.md"),
    ("What uses of risk scores are prohibited?", "09_Governance/Governance_Framework.md"),
    ("What is the licence of the IBM dataset?", "09_Governance/Data_Licence_and_Provenance.md"),
    ("What is the grain of the fact table?", "10_Documentation/03_Data_Model.md"),
    ("Which data quality checks were run?", "10_Documentation/02_Data_Quality_Report.md"),
    ("How does the assistant refuse unsafe questions?", "10_Documentation/08_AI_Assistant_Report.md"),
    ("How do I refresh the Power BI report?", "07_PowerBI/POWERBI_GUIDE.md"),
    ("What did the technical audit find about model packaging?", "10_Documentation/07_Technical_Audit.md"),
    ("How do I run the project on Windows?", "10_Documentation/Windows_Setup_and_Run_Guide.md"),
]


def evaluate(k: int = 3) -> dict:
    rows = []
    for q, expected in EVAL:
        srcs = [c.source for c, _ in retrieve(q, k)]
        rows.append({"question": q, "expected": expected, "hit": expected in srcs, "top": srcs[:k]})
    res = {"k": k, "questions": len(rows), "recall_at_k": round(sum(r["hit"] for r in rows) / len(rows), 3), "rows": rows}
    (ROOT / "rag/retrieval_eval.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        print(build())
    elif cmd == "ask":
        print(json.dumps(answer(" ".join(sys.argv[2:])), indent=2))
    elif cmd == "eval":
        r = evaluate(); print({k: v for k, v in r.items() if k != "rows"})
        for row in r["rows"]:
            if not row["hit"]:
                print("MISS", row["question"], "->", row["top"])
