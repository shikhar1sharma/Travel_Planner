# Trip Planner: Project Brief

## Purpose
An AI trip planner built to learn and demonstrate AI Engineer skills. Users describe a trip in plain language and receive a validated, constraint-checked itinerary. Flights and hotels use sandbox or mock data. No real payments.

The project doubles as interview prep. Every major component must have a written reason for its choice, an eval, and a measured cost and latency.

## Goals
1. Ship a deployed service with an eval suite and a trade-off document.
2. Cover: structured outputs, RAG, agents, evals, security, serving, cloud, and fine-tuning experiments.
3. Keep spend low: local or free-tier models for development, paid APIs only for final evals.

## Non-goals
- Real booking, payments or ticketing.
- A polished front end. A simple UI or API docs page is enough.

## Stack
- Python 3.12, FastAPI, Pydantic, pytest
- Models: one API model plus one small open model (Ollama locally, vLLM later)
- Vector store: pgVector in Docker (or Chroma for the first version)
- Orchestration: LangGraph
- Tooling: Docker, GitHub Actions, structured logging, tracing
- Cloud (last): AWS (Bedrock and a container deployment)

## Repo layout
```
src/
  api/          FastAPI routes
  schemas/      Pydantic models (TripRequest, Itinerary, Segment)
  prompts/      Versioned prompt files
  rag/          Ingestion, chunking, retrieval, reranking
  agents/       LangGraph graph, tools, state
  tools/        Flight, hotel, weather, maps (mock or sandbox)
  observability/ Logging, token and cost tracking
tests/
evals/          Eval cases, runners, reports
docs/           Brief, architecture, trade-offs
notes/          One short note per concept built
```

## Build order
| Phase | Weeks | Deliverable | Concepts |
|---|---|---|---|
| 1 | 1 | `POST /plan` returns a validated itinerary from free text; 15 to 20 eval cases; token, cost and latency logging | Prompting, structured outputs, evals |
| 2 | 2-3 | RAG over destination guides with citations, metadata filters, hybrid search | RAG, retrieval evals |
| 3 | 4-5 | LangGraph agent with flight and hotel tools, human approval before booking, checkpointing | Agents, security |
| 4 | 6-7 | Evals in CI, Docker, caching, cost dashboard, AWS deployment | Serving, cloud, LLMOps |
| 5 | 8+ | Distillation (large model labels trip requests, small model fine-tuned with LoRA), optional DPO from thumbs up/down, vLLM comparison | Fine-tuning, preference optimization, inference |
| 6 | 10+ | Hardening and breadth items below (choice-justification doc, context engineering, online evals, load test, guardrails, MCP, multimodal, ingestion) | Interview breadth |

## Phase 6: hardening and breadth items
1. **Choice-justification doc:** compare pgVector vs Milvus vs Pinecone and two embedding models with your own measured recall, latency and cost. One page, ending in a recommendation.
2. **Context engineering and memory:** deduplication, compression, conversation memory, long-context trade-offs. Measure the effect on quality and cost.
3. **Online evaluation:** thumbs up/down capture, A/B test of two prompt or model versions, drift monitoring on request types.
4. **Load testing and scaling:** run a simple load test (Locust or k6), add queueing and rate limiting, and write a "what breaks at 100x users" note.
5. **Guardrails and responsible AI:** input and output filtering, PII detection and redaction, refusal behavior, and a short risk register.
6. **MCP:** expose one tool (for example, weather or flight search) through an MCP server and call it from the agent.
7. **Multimodal or multilingual extension:** parse a booking PDF or image, or support one extra language, and add eval cases for it.
8. **Ingestion at scale:** parse messy documents, update incrementally, re-index safely, and track data freshness.

## Eval plan
- **Constraint checks (code):** budget respected, dates valid, no overlapping segments, opening hours, schema valid.
- **Retrieval:** recall@k and MRR on a hand-labeled question set.
- **Answer quality:** LLM-as-judge with a rubric (relevance, feasibility, faithfulness to retrieved sources), spot-checked by hand.
- **Agent:** tool-call accuracy, correct handling of tool failures, approval step never skipped.
- **Operational:** p50 and p95 latency, tokens and cost per trip.
- Run the suite on every prompt or model change. Track results in `evals/reports/`.

## Security checklist
- Treat retrieved text, reviews and web content as untrusted input (prompt injection).
- Tools get least privilege; booking requires explicit human approval.
- No secrets in the repo; use `.env` and `.env.example`.
- Redact personal data from logs.

## Working rules
- Type hints everywhere; tests before or with each feature.
- Explain trade-offs before choosing a library or model.
- Keep prompts in files, versioned, and covered by evals.
- Write a short note in `notes/` after each concept: what was built, why this choice, what changes at scale.
- Commit small and often.

## Interview prep outside the project
The project covers about 60 to 70% of the interview. Track the rest separately:
- **Coding:** 3 to 4 LeetCode mediums a week (arrays, hash maps, trees, graphs). Explain complexity out loud.
- **System design drills:** 6 to 8 different problems using CRISP (clarify, requirements, constraints, success metrics, priorities) and MECE components. Examples: support agent, document extraction, multilingual RAG, fraud detection with an LLM layer, code review agent.
- **Concept depth:** transformers, attention, tokenization, sampling, KV cache, LoRA, RLHF and DPO. Use the Step 2 study guide and its self-check questions.
- **ML and statistics refresh:** short pass on bias-variance, regularization, metrics, imbalanced data and A/B testing.
- **Behavioral:** 6 to 8 STAR stories (ownership, production incident, disagreement, ambiguity, deadline, failure). Practice stating results in business terms.
- **AWS certification:** AIF-C01 first, then the Generative AI Developer Professional track.
- **Mocks:** 6 to 8 full mock rounds, with notes on communication and structure after each.

## Interview story to build toward
For each phase, be ready to answer: what problem, which options were considered, why this one, how it was measured, what changes at 100x users, and what failed along the way.

## First task
Scaffold the repo, create `TripRequest` and `Itinerary` Pydantic models, add `POST /plan` with retries on invalid output, and write the first 15 eval cases.
