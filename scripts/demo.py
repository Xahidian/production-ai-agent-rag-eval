import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from app.agent import RagAgent
agent=RagAgent()
for q in ["How many days per week can employees work remotely?","What is the company share price today?"]:
    a=agent.ask(q); print(f"\nQ: {q}\nA: {a.answer}\nCitations: {[c['source'] for c in a.citations]} refused={a.refused} mode={a.mode}")
