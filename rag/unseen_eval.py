"""Unseen retrieval hold-out for TalentIQ RAG (added 4 Dec 2026, Shambhavi Jha with AI assistance).

20 questions written BEFORE running any retriever on them, phrased as users would ask and avoiding
document-title vocabulary. A hit = any acceptable source in the top k. Never tune the retriever on these;
write a new hold-out instead. Usage: python rag/unseen_eval.py  -> rag/retrieval_eval_unseen.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

D="10_Documentation/"; G="09_Governance/"
UNSEEN = [
 ("Why can we not report a yearly turnover figure for this company?", [D+"01_Problem_Statement.md", D+"02_Data_Quality_Report.md", "README.md"]),
 ("Which three pay rate columns were left out and why?", [D+"02_Data_Quality_Report.md", D+"03_Data_Model.md"]),
 ("What happens to the pipeline if someone edits the raw CSV file?", [D+"02_Data_Quality_Report.md", G+"Data_Licence_and_Provenance.md", G+"lineage.md", D+"07_Technical_Audit.md"]),
 ("Is it allowed to use the risk score when deciding who gets fired?", [G+"Governance_Framework.md", G+"Model_Card.md"]),
 ("How many older employees who left did the classifier miss?", [D+"04_ML_Evaluation_Report.md", G+"Model_Card.md"]),
 ("Which decision cut-off was used for flagging people and how was it picked?", [D+"04_ML_Evaluation_Report.md", G+"Model_Card.md"]),
 ("Did random forest or gradient boosting do better than logistic regression?", [D+"04_ML_Evaluation_Report.md"]),
 ("Are the learning gain numbers real observations?", [D+"06_Training_Effectiveness_Demo.md", "README.md"]),
 ("What fields were removed from the Brazilian absence records for privacy?", [D+"12_External_Benchmarks.md"]),
 ("Can the US quit rates be compared directly with the IBM 16.1 percent?", [D+"12_External_Benchmarks.md", "README.md"]),
 ("Why is there no calendar or date table in the warehouse?", [D+"03_Data_Model.md", D+"10_Technical_Architecture_Review.md", D+"02_Data_Quality_Report.md"]),
 ("What should HR do first for new joiners who are working overtime?", [D+"05_Business_Recommendations_and_Roadmap.md", "08_AI_Insights/AI_Insights_Report.md"]),
 ("Does the chatbot use a large language model to answer?", [D+"08_AI_Assistant_Report.md", "README.md", D+"09_Application_Guide.md"]),
 ("How did the assistant score on questions it had never seen?", [D+"08_AI_Assistant_Report.md", "README.md"]),
 ("Why was a vector database or MLflow not added?", [D+"10_Technical_Architecture_Review.md"]),
 ("Why was the HRDataset from Kaggle rejected?", [D+"11_Dataset_Evaluation_and_Integration_Plan.md", G+"Data_Licence_and_Provenance.md"]),
 ("What should I set the DataFolder parameter to?", ["07_PowerBI/POWERBI_GUIDE.md", "README.md", D+"Windows_Setup_and_Run_Guide.md"]),
 ("PowerShell says running scripts is disabled when I activate the venv, what do I do?", [D+"Windows_Setup_and_Run_Guide.md"]),
 ("How does a field travel from the source file into a dashboard measure?", [G+"lineage.md", D+"03_Data_Model.md"]),
 ("Under which licence can the IBM employee file be shared?", [G+"Data_Licence_and_Provenance.md", "README.md"]),
]


def evaluate(k: int = 3) -> dict:
    from talentiq import rag
    rows = []
    for q, ok in UNSEEN:
        got = [c.source for c, _ in rag.retrieve(q, k)]
        rows.append({"question": q, "acceptable": ok, "retrieved": got, "hit": any(g in ok for g in got)})
    hits = sum(r["hit"] for r in rows)
    return {"k": k, "questions": len(rows), "hits": hits, "recall_at_k": round(hits / len(rows), 3),
            "note": "Unseen hold-out; recorded 4 Dec 2026: hybrid 17/20, previous TF-IDF retriever 16/20.", "results": rows}


if __name__ == "__main__":
    res = evaluate()
    (ROOT / "rag/retrieval_eval_unseen.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"unseen recall@{res['k']}: {res['hits']}/{res['questions']} = {res['recall_at_k']}")
