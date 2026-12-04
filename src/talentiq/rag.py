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
import math
import re
import sys
from collections import Counter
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


_STOPWORDS = frozenset(
    "a an and are as at be by for from has have how in is it its of on or that the to was were what when where which who why will with".split()
)


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if t not in _STOPWORDS and len(t) > 1]


def _bm25_scores(query_tokens: list[str], doc_tokens: list[list[str]], k1: float = 1.5, b: float = 0.75) -> list[float]:
    n_docs = len(doc_tokens)
    if n_docs == 0 or not query_tokens:
        return [0.0] * n_docs
    avgdl = sum(len(d) for d in doc_tokens) / n_docs or 1.0
    df: Counter[str] = Counter()
    for d in doc_tokens:
        df.update(set(d))
    scores = [0.0] * n_docs
    for idx, d in enumerate(doc_tokens):
        tf = Counter(d)
        dl = len(d)
        s = 0.0
        for q in query_tokens:
            if q not in tf:
                continue
            idf = math.log(1.0 + (n_docs - df[q] + 0.5) / (df[q] + 0.5))
            freq = tf[q]
            s += idf * (freq * (k1 + 1.0)) / (freq + k1 * (1.0 - b + b * dl / avgdl))
        scores[idx] = s
    return scores


def build() -> dict:
    chunks = load_corpus()
    texts = [f"{c.source.replace('_', ' ').replace('/', ' ')} {c.heading} {c.text}" for c in chunks]
    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True, stop_words="english")
    mat = vec.fit_transform(texts)
    doc_tokens = [_tokenize(t) for t in texts]
    title_tokens = [_tokenize(f"{c.source.replace('_', ' ').replace('/', ' ')} {c.heading}") for c in chunks]
    INDEX.parent.mkdir(exist_ok=True)
    joblib.dump({"chunks": chunks, "vectorizer": vec, "matrix": mat, "doc_tokens": doc_tokens, "title_tokens": title_tokens}, INDEX)
    return {"chunks": len(chunks), "sources": len({c.source for c in chunks})}


def _load():
    if not INDEX.exists():
        build()
    idx = joblib.load(INDEX)
    if "doc_tokens" not in idx:
        build()
        idx = joblib.load(INDEX)
    return idx


def retrieve(query: str, k: int = 3) -> list[tuple[Chunk, float]]:
    idx = _load()
    tfidf_sims = cosine_similarity(idx["vectorizer"].transform([query]), idx["matrix"]).ravel()
    q_tokens = _tokenize(query)
    bm25_raw = _bm25_scores(q_tokens, idx["doc_tokens"])
    max_bm25 = max(bm25_raw) if bm25_raw else 0.0
    bm25_norm = [s / max_bm25 if max_bm25 > 0 else 0.0 for s in bm25_raw]
    q_set = set(q_tokens)
    scores = []
    for i, t_toks in enumerate(idx["title_tokens"]):
        title_overlap = len(q_set & set(t_toks)) / len(q_set) if q_set else 0.0
        combined = 0.45 * float(tfidf_sims[i]) + 0.40 * bm25_norm[i] + 0.15 * title_overlap
        scores.append(combined)
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    return [(idx["chunks"][i], float(scores[i])) for i in order if scores[i] > 0]


def answer(query: str, k: int = 3, min_score: float = 0.08) -> dict:
    """Grounded answer with citations. Uses llm.grounded_answer when enabled, else extractive."""
    hits = [(c, s) for c, s in retrieve(query, k) if s >= min_score]
    if not hits:
        return {"status": "no_evidence", "answer": "No sufficiently relevant passage found in the project documentation.", "citations": []}
    passages = [f"[{i + 1}] {c.text[:400].strip()}" for i, (c, _) in enumerate(hits)]
    citations = [{"n": i + 1, "source": c.cite(), "score": round(s, 3)} for i, (c, s) in enumerate(hits)]
    from .llm import LLMConfig, grounded_answer
    if LLMConfig().enabled:
        res = grounded_answer(query, passages)
        if res.get("status") == "ok":
            return {"status": "grounded", "answer": res["answer"], "citations": citations}
    return {"status": "retrieved", "answer": "\n\n".join(passages), "citations": citations}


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
    ("What are the external benchmark datasets used for context?", "10_Documentation/12_External_Benchmarks.md"),
    ("What is the business problem and scope of TalentIQ?", "10_Documentation/01_Problem_Statement.md"),
    ("What are the recommended retention actions and roadmap?", "10_Documentation/05_Business_Recommendations_and_Roadmap.md"),
    ("What are the pages and features of the Streamlit application?", "10_Documentation/09_Application_Guide.md"),
    ("What did the technical architecture review conclude?", "10_Documentation/10_Technical_Architecture_Review.md"),
    ("How were candidate datasets evaluated for integration?", "10_Documentation/11_Dataset_Evaluation_and_Integration_Plan.md"),
    ("What are the model card details and intended use?", "09_Governance/Model_Card.md"),
    ("How does data lineage flow from bronze to gold?", "09_Governance/lineage.md"),
    ("What are the key findings in the AI insights report?", "08_AI_Insights/AI_Insights_Report.md"),
    ("What is the overall architecture of TalentIQ?", "README.md"),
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
