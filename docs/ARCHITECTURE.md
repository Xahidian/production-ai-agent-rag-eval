# Architecture
```text
Question -> Guardrails -> TF-IDF retrieval -> Context check -> Generator -> Citations + trace
                              |                                  |
                         sample docs                    offline extractive (default)
                                                        or OpenAI-compatible LLM (optional env)
```
Design choices: offline-first so reviewers need no API key; extractive default cannot invent text beyond retrieved sentences; weak matches refuse; every non-refusal carries source, score and excerpt; trace makes each step auditable. The `Retriever` interface is the seam for embeddings + a vector database, and `RagAgent._llm_answer` is the seam for a hosted model.
