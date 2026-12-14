from fastapi import FastAPI,HTTPException
from fastapi.responses import HTMLResponse
from .ui import INDEX_HTML
from pydantic import BaseModel,Field
from . import __version__
from .agent import RagAgent
app=FastAPI(title="Production AI Agent with RAG + Evaluation",version=__version__,description="Ask questions over sample company documents. Runs offline without an API key; every answer carries citations or an explicit refusal.")
agent=RagAgent()
class AskRequest(BaseModel):
    question:str=Field(...,min_length=1,max_length=1000,examples=["How many days per week can employees work remotely?"])
    top_k:int=Field(default=3,ge=1,le=5)
@app.get("/",response_class=HTMLResponse,include_in_schema=False)
def home(): return INDEX_HTML
@app.get("/health")
def health(): return {"status":"ok","version":__version__,"documents":agent.retriever.sources,"mode":"offline-extractive unless LLM_API_KEY is set"}
@app.get("/documents")
def documents(): return {"documents":agent.retriever.sources,"chunks":len(agent.retriever.chunks)}
@app.post("/ask")
def ask(req:AskRequest):
    result=agent.ask(req.question,top_k=req.top_k)
    return agent.as_dict(result)
