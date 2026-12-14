from pathlib import Path
from app.rag import Retriever
def test_retrieval_ranks_relevant_doc():
    r=Retriever(Path("data/docs")); hits=r.search("priority one incident response",top_k=3)
    assert hits and hits[0].source=="support.md" and hits[0].score>0
