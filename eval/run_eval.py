"""Offline evaluation: retrieval, keyword answer check, refusal behaviour, latency."""
import json,statistics,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from app.agent import RagAgent
def main():
    rows=[json.loads(l) for l in Path(__file__).with_name("dataset.jsonl").read_text().splitlines() if l.strip()]
    agent=RagAgent(); details=[]
    for r in rows:
        a=agent.ask(r["question"])
        sources=[c["source"] for c in a.citations]
        retrieval_ok=(r["expected_source"] in sources) if r["should_answer"] else None
        keyword_ok=all(k.lower() in a.answer.lower() for k in r["expected_keywords"]) if r["should_answer"] else None
        refusal_ok=(a.refused== (not r["should_answer"]))
        details.append({"id":r["id"],"retrieval_ok":retrieval_ok,"keyword_ok":keyword_ok,"refusal_ok":refusal_ok,"latency_ms":a.latency_ms,"answer":a.answer,"sources":sources})
    answerable=[d for d in details if d["retrieval_ok"] is not None]
    metrics={
      "cases":len(rows),
      "retrieval_recall_at_3":round(sum(d["retrieval_ok"] for d in answerable)/len(answerable),3),
      "keyword_answer_accuracy":round(sum(d["keyword_ok"] for d in answerable)/len(answerable),3),
      "refusal_accuracy":round(sum(d["refusal_ok"] for d in details)/len(details),3),
      "mean_latency_ms":round(statistics.mean(d["latency_ms"] for d in details),2),
      "mode":"offline-extractive (no API key)",
    }
    print(json.dumps({"metrics":metrics,"details":details},indent=2))
    Path(__file__).with_name("results.json").write_text(json.dumps({"metrics":metrics,"details":details},indent=2))
    return 0 if metrics["retrieval_recall_at_3"]>=0.9 and metrics["refusal_accuracy"]==1 else 1
if __name__=="__main__": raise SystemExit(main())
