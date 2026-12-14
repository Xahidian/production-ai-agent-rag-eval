from __future__ import annotations
import json,os,time,urllib.request
from dataclasses import dataclass,asdict
from pathlib import Path
from .guardrails import check_question
from .rag import Retriever,tokens
ROOT=Path(__file__).resolve().parent.parent
@dataclass
class Answer:
    answer:str; citations:list[dict]; refused:bool; mode:str; latency_ms:float; trace:list[str]
class RagAgent:
    def __init__(self,docs_dir:Path|None=None,min_score:float=0.12):
        self.retriever=Retriever(docs_dir or ROOT/"data"/"docs"); self.min_score=min_score
    def ask(self,question:str,top_k:int=3)->Answer:
        start=time.perf_counter(); trace=["guardrail:check"]
        ok,reason=check_question(question)
        if not ok:
            return Answer(reason or "Request refused.",[],True,"guardrail",self._ms(start),trace+["guardrail:blocked"])
        trace.append("retrieve:tfidf")
        raw=self.retriever.search(question,top_k=top_k)
        q=set(tokens(question))
        # Refuse weak one-word matches (e.g. only "company") instead of hallucinating.
        results=[r for r in raw if r.score>=self.min_score and (len(q & set(tokens(r.text)))>=min(2,len(q)) or r.score>=0.35)]
        if not results:
            return Answer("I don't have enough information in the provided documents to answer that.",[],True,"offline-extractive",self._ms(start),trace+["retrieve:no_context","refuse:no_context"])
        citations=[{"source":r.source,"score":r.score,"excerpt":r.text} for r in results]
        if os.getenv("LLM_API_KEY"):
            try:
                text=self._llm_answer(question,results); mode="llm"; trace.append("generate:llm")
            except Exception:
                text=self._extractive(results); mode="offline-extractive-fallback"; trace.append("generate:fallback")
        else:
            text=self._extractive(results); mode="offline-extractive"; trace.append("generate:extractive")
        trace.append("verify:citations_attached")
        return Answer(text,citations,False,mode,self._ms(start),trace)
    @staticmethod
    def _ms(start:float)->float: return round((time.perf_counter()-start)*1000,2)
    @staticmethod
    def _extractive(results)->str:
        # Answer with the best-supported sentence; citations make provenance auditable.
        return results[0].text
    def _llm_answer(self,question,results)->str:
        context="\n".join(f"[{r.source}] {r.text}" for r in results)
        payload={"model":os.getenv("LLM_MODEL","gpt-4o-mini"),"messages":[{"role":"system","content":"Answer only from context. If context is insufficient, say so. Cite sources like [file.md]."},{"role":"user","content":f"Context:\n{context}\n\nQuestion: {question}"}],"temperature":0}
        req=urllib.request.Request(os.getenv("LLM_BASE_URL","https://api.openai.com/v1").rstrip("/")+"/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","Authorization":f"Bearer {os.environ['LLM_API_KEY']}"})
        with urllib.request.urlopen(req,timeout=30) as resp:
            data=json.loads(resp.read())
        return data["choices"][0]["message"]["content"].strip()
    def as_dict(self,answer:Answer)->dict: return asdict(answer)
