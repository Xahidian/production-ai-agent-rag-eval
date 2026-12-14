---
title: Production AI Agent with RAG + Evaluation
emoji: 🤖
colorFrom: blue
colorTo: green
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
python_version: 3.12
pinned: false
license: mit
short_description: Grounded RAG agent with citations, refusal and evaluation
---

# Production AI Agent with RAG + Evaluation

A production-style AI agent that answers questions **only from provided documents**, shows its **citations**, **refuses** when the documents do not contain the answer, blocks basic **prompt injection**, and is measured by an **offline evaluation suite**.

**Runs with no API key.** A recruiter can clone it, run one command, and see it work. An OpenAI-compatible LLM can be enabled later through environment variables — it is optional, never required.

> **Live demo:** [huggingface.co/spaces/Xahidian/production-ai-agent-rag-eval](https://huggingface.co/spaces/Xahidian/production-ai-agent-rag-eval) — ask a question, see the cited answer, or try an unknown question to see it refuse. No account or API key needed.

> Built by Md Zahid — Doctoral Researcher at LUT University (AI & software testing), connecting PhD work on AI agents and evaluation with production engineering practice: APIs, guardrails, tests, Docker, and CI.

## Why this project exists

Many RAG demos answer confidently even when retrieval found nothing relevant. In production that is the failure mode that matters. This project focuses on the parts employers actually ask about:

- **Grounded answers** — every non-refusal carries source file, retrieval score, and excerpt.
- **Honest refusal** — weak or missing context returns “I don't have enough information…”, not a guess.
- **Guardrails** — prompt-injection patterns and oversized input are blocked before retrieval.
- **Evaluation, not vibes** — a labelled dataset measures retrieval, answer correctness, and refusal behaviour, with quality gates in CI.
- **Auditable trace** — each response lists the agent steps taken.
- **Offline-first** — deterministic extractive mode needs no key, no network, and no cost, so behaviour is reproducible in tests and CI.

## Demo

```bash
python scripts/demo.py
```

```text
Q: How many days per week can employees work remotely?
A: Employees may work remotely up to three days per week with manager approval.
Citations: ['remote-work.md', ...] refused=False mode=offline-extractive

Q: What is the company share price today?
A: I don't have enough information in the provided documents to answer that.
Citations: [] refused=True mode=offline-extractive
```

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
# Open http://127.0.0.1:8000/  (recruiter web UI — type a question, see citations/refusal)
# API docs: http://127.0.0.1:8000/docs
```

Ask a question:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"How many days per week can employees work remotely?"}'
```

Response (abridged):

```json
{
  "answer": "Employees may work remotely up to three days per week with manager approval.",
  "citations": [{"source": "remote-work.md", "score": 0.6604, "excerpt": "Employees may work remotely..."}],
  "refused": false,
  "mode": "offline-extractive",
  "latency_ms": 0.71,
  "trace": ["guardrail:check", "retrieve:tfidf", "generate:extractive", "verify:citations_attached"]
}
```

Or run the Gradio demo (the Hugging Face Space entry point, same agent logic):

```bash
python app.py
# Open the local Gradio URL printed in the terminal
```

Or with Docker:

```bash
docker compose up --build
```

## API

| Endpoint | Purpose |
|---|---|
| `GET /` | Recruiter web UI (question box, example prompts, citations, refusal demo) |
| `GET /health` | Status, version, indexed documents, current mode |
| `GET /documents` | Indexed source files and chunk count |
| `POST /ask` | `{"question": "...", "top_k": 3}` → answer, citations, refusal flag, mode, latency, trace |
| `GET /docs` | Interactive OpenAPI documentation |

## Architecture

```text
Question
  -> Guardrails (injection / length checks)
  -> TF-IDF retrieval over data/docs/*.md
  -> Context-strength check (weak match => refuse)
  -> Generator: offline extractive (default) OR OpenAI-compatible LLM (optional)
  -> Answer + citations + trace
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). The retriever is intentionally dependency-free TF-IDF so the project runs anywhere; `app/rag.py:Retriever` is the documented seam for swapping in embeddings and a vector database, and `app/agent.py:RagAgent._llm_answer` is the seam for a hosted model.

## Evaluation

```bash
python eval/run_eval.py
```

12 labelled cases (10 answerable, 1 unknown, 1 prompt injection) over the 5 sample documents. Latest verified run, offline mode, 14 Dec 2026:

| Metric | Result |
|---|---|
| Retrieval recall@3 | **1.00** |
| Keyword answer accuracy | **1.00** |
| Refusal accuracy | **1.00** |
| Mean latency | **0.13 ms** |

Honest scope: this is a small regression/smoke dataset over sample documents, not a production benchmark. It exists to catch regressions — during development it caught a real bug where an unknown question was answered from a weak one-word match; the context-strength check was added and the case now refuses correctly. See [docs/EVALUATION.md](docs/EVALUATION.md).

## Tests and CI

```bash
python -m pytest -q   # 12 tests: agent, guardrails, retrieval, API
```

GitHub Actions (`.github/workflows/ci.yml`) runs tests, the evaluation quality gates, and a Docker build on every push and pull request.

## Optional LLM mode

Copy `.env.example` to `.env` and set `LLM_API_KEY` (plus optional `LLM_BASE_URL` / `LLM_MODEL` for any OpenAI-compatible endpoint). The model is instructed to answer only from retrieved context and cite sources. If the LLM call fails, the agent falls back to extractive mode instead of erroring. No secrets are committed; `.env` is git-ignored.

## Project structure

```text
app.py          Gradio wrapper (Hugging Face Space) reusing the same agent logic
app/            FastAPI app, agent orchestration, TF-IDF retriever, guardrails
data/docs/      Sample company documents (remote work, expenses, security, onboarding, support SLA)
eval/           Labelled dataset + evaluation runner with quality gates
tests/          Pytest suite (agent, API, retrieval)
scripts/        One-command demo
docs/           Architecture and evaluation notes
Dockerfile, docker-compose.yml, Makefile, .github/workflows/ci.yml
```

## Roadmap

- Embedding retrieval + vector store behind the existing `Retriever` interface
- Larger labelled evaluation set, faithfulness scoring, adversarial cases
- Authentication, rate limiting, and structured logging for a public deployment
- Streaming responses

## Licence

MIT — see [LICENSE](LICENSE).
