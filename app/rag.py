from __future__ import annotations
import math,re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
STOP={"a","an","the","is","are","what","how","when","within","must","be","to","of","for","in","on","do","does","can","many","much"}
def _stem(t:str)->str:
    for suf in ("ingly","edly","ing","ed","es","s"):
        if len(t)>4 and t.endswith(suf): return t[:-len(suf)]
    return t
def tokens(text:str)->list[str]:
    return [_stem(t) for t in re.findall(r"[a-z0-9]+",text.lower()) if t not in STOP]
@dataclass(frozen=True)
class Chunk:
    source:str; text:str; index:int
@dataclass(frozen=True)
class SearchResult:
    source:str; text:str; score:float
class Retriever:
    """Dependency-free TF-IDF retriever. Swap this class for embeddings/vector DB in production."""
    def __init__(self,docs_dir:Path):
        self.chunks=[]
        for path in sorted(docs_dir.glob("*.md")):
            text="\n".join(l for l in path.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#")).strip()
            sentences=[s.strip() for s in re.split(r"(?<=[.!?])\s+",text.replace("\n"," ")) if s.strip()]
            for i,s in enumerate(sentences): self.chunks.append(Chunk(path.name,s,i))
        df=Counter()
        for c in self.chunks: df.update(set(tokens(c.text)))
        n=max(len(self.chunks),1)
        self.idf={t:math.log((n+1)/(c+1))+1 for t,c in df.items()}
        self.vectors=[self._vector(c.text) for c in self.chunks]
    def _vector(self,text:str)->dict[str,float]:
        counts=Counter(tokens(text)); vec={t:(1+math.log(c))*self.idf.get(t,1.0) for t,c in counts.items()}
        norm=math.sqrt(sum(v*v for v in vec.values())) or 1.0
        return {t:v/norm for t,v in vec.items()}
    def search(self,query:str,top_k:int=3)->list[SearchResult]:
        q=self._vector(query); scored=[]
        for chunk,vec in zip(self.chunks,self.vectors):
            score=sum(q.get(t,0)*v for t,v in vec.items())
            if score>0: scored.append(SearchResult(chunk.source,chunk.text,round(score,4)))
        return sorted(scored,key=lambda r:r.score,reverse=True)[:top_k]
    @property
    def sources(self)->list[str]: return sorted({c.source for c in self.chunks})
