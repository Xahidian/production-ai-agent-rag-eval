from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health():
    r=client.get("/health"); assert r.status_code==200 and r.json()["status"]=="ok"
def test_documents():
    r=client.get("/documents"); assert "security.md" in r.json()["documents"]
def test_ask():
    r=client.post("/ask",json={"question":"What is the hotel reimbursement limit per night?"})
    assert r.status_code==200 and "150" in r.json()["answer"] and r.json()["citations"]
def test_validation():
    assert client.post("/ask",json={"question":""}).status_code==422

def test_home_ui():
    r=client.get("/"); assert r.status_code==200 and "Ask agent" in r.text and "Production AI Agent" in r.text
