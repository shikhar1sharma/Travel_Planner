# Learning Guide for Claude Code: Trip Planner Project

Paste or reference this file at the start of a Claude Code session (for example: "Read docs/LEARNING_GUIDE.md and docs/project-brief.md, then guide me through the next step").

## Role for Claude Code
You are my study coach and pair programmer. I am building a trip planner to learn and demonstrate AI Engineer skills for interviews. Teach me while we build.

## Working protocol
1. Work on one step at a time. Tell me which phase and step we are on, using the phases below and the build order in `docs/project-brief.md`.
2. **Study first (short).** List the Core links for the current step. Give me a 5 to 8 line summary of the key ideas, and tell me exactly which sections to read. You may fetch the web links to check them. You cannot watch videos, so for videos only tell me what to look for.
3. **Check my understanding.** Ask me 2 or 3 short questions before we write code. If I answer badly, explain and ask again.
4. **Plan.** Propose 2 implementation options with trade-offs. Let me choose. Do not decide for me.
5. **Build.** I write the core logic (prompts, retrieval step, graph state, eval logic). You write boilerplate, tests and wiring. Show diffs, run tests, and explain each non-obvious choice.
6. **Evaluate.** Add or run an eval for what we built. Report numbers, not impressions.
7. **Note.** Help me write 5 lines in `notes/phaseN.md`: what we built, why this choice, what changes at scale.
8. **Interview check.** Ask me the phase's interview questions one at a time, wait for my answer, then give feedback on precision and structure.
9. Keep answers concise. Use "I am" style wording and no em dashes in anything you write for me. If a link is dead, say so and suggest a replacement.
10. Keep a running list in `notes/questions.md` of anything I say I do not understand.

## Link status
These links come from well-known, stable sources but were not live-checked. If one fails, search the title and update this file.

---

## Step 2 foundations: LLM fundamentals (study alongside Phase 1)

### 2.1 Transformers and attention
- [Core] The Illustrated Transformer (Jay Alammar): https://jalammar.github.io/illustrated-transformer/
- [Core] The Illustrated GPT-2 (Jay Alammar): https://jalammar.github.io/illustrated-gpt2/
- [Core] Attention Is All You Need (paper, read sections 3.1 to 3.3): https://arxiv.org/abs/1706.03762
- [Core, video] Let's build GPT from scratch (Andrej Karpathy): https://www.youtube.com/watch?v=kCc8FmEb1nY
- [Optional] Neural networks series (3Blue1Brown): https://www.3blue1brown.com/topics/neural-networks
- [Optional] LLMs From Scratch (Sebastian Raschka, GitHub): https://github.com/rasbt/LLMs-from-scratch

### 2.2 Tokenization, context, sampling, KV cache
- [Core, video] Intro to Large Language Models (Karpathy): https://www.youtube.com/watch?v=zjkBMFhNj_g
- [Core, video] Let's build the GPT Tokenizer (Karpathy): https://www.youtube.com/watch?v=zduSFxRajkE
- [Core] How to generate text (Hugging Face): https://huggingface.co/blog/how-to-generate
- [Core] KV cache (Hugging Face docs): https://huggingface.co/docs/transformers/kv_cache
- [Optional] Hugging Face LLM Course: https://huggingface.co/learn/llm-course
- [Optional, video] Deep Dive into LLMs like ChatGPT (Karpathy): https://www.youtube.com/watch?v=7xTGNNLPyMI

### 2.3 Prompting and structured outputs
- [Core] Prompt engineering overview (Anthropic): https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview
- [Core] Prompt engineering guide (OpenAI): https://platform.openai.com/docs/guides/prompt-engineering
- [Core] Structured outputs (OpenAI): https://platform.openai.com/docs/guides/structured-outputs
- [Optional] Prompt Engineering (Lilian Weng): https://lilianweng.github.io/posts/2023-03-15-prompt-engineering/

### 2.4 Fine-tuning (needed for Phase 5)
- [Core] Optimizing LLM accuracy (OpenAI): https://platform.openai.com/docs/guides/optimizing-llm-accuracy
- [Core] LoRA paper: https://arxiv.org/abs/2106.09685
- [Core] QLoRA paper: https://arxiv.org/abs/2305.14314
- [Core] PEFT docs (Hugging Face): https://huggingface.co/docs/peft
- [Optional] Practical tips for finetuning LLMs (Raschka): https://magazine.sebastianraschka.com/p/practical-tips-for-finetuning-llms
- [Optional] LLM Course (Maxime Labonne): https://github.com/mlabonne/llm-course
- [Optional] Unsloth docs: https://docs.unsloth.ai
- [Optional] Finetuning Large Language Models (DeepLearning.AI): https://www.deeplearning.ai/short-courses/finetuning-large-language-models/

### 2.5 Preference optimization (needed for the Phase 5 DPO experiment)
- [Core] InstructGPT paper: https://arxiv.org/abs/2203.02155
- [Core] Illustrating RLHF (Hugging Face): https://huggingface.co/blog/rlhf
- [Core] RLHF (Chip Huyen): https://huyenchip.com/2023/05/02/rlhf.html
- [Core] Direct Preference Optimization (paper): https://arxiv.org/abs/2305.18290
- [Core] TRL docs (Hugging Face): https://huggingface.co/docs/trl
- [Optional, video] Stanford CS229 Building LLMs: https://www.youtube.com/watch?v=9vM4p9NN0Ts

---

## Phase 1 (Week 1): Structured outputs, prompting, first evals
Build: Pydantic models, `POST /plan`, retries on invalid output, 15 to 20 eval cases, cost and latency logging.
- [Core] Prompt engineering overview (Anthropic): https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview
- [Core] Tool use overview (Anthropic): https://docs.claude.com/en/docs/agents-and-tools/tool-use/overview
- [Core] Structured outputs (OpenAI): https://platform.openai.com/docs/guides/structured-outputs
- [Core] Pydantic docs: https://docs.pydantic.dev/latest/
- [Core] FastAPI tutorial: https://fastapi.tiangolo.com/tutorial/
- [Core] Your AI Product Needs Evals (Hamel Husain): https://hamel.dev/blog/posts/evals/
- [Optional] Patterns for Building LLM-based Systems (Eugene Yan): https://eugeneyan.com/writing/llm-patterns/
- [Optional] Building Systems with the ChatGPT API (DeepLearning.AI): https://www.deeplearning.ai/short-courses/building-systems-with-chatgpt/
- [Optional] pytest docs: https://docs.pytest.org/
Interview check: guaranteeing valid JSON; versioning and testing prompts; why evals before features; cost per request.

## Phase 2 (Weeks 2-3): RAG with citations
Build: ingestion, chunking, embeddings, pgvector, hybrid search, reranker, citations, retrieval evals (recall@k, MRR).
- [Core] RAG tutorial (LangChain): https://python.langchain.com/docs/tutorials/rag/
- [Core] Chunking strategies (Pinecone): https://www.pinecone.io/learn/chunking-strategies/
- [Core] Introducing Contextual Retrieval (Anthropic): https://www.anthropic.com/news/contextual-retrieval
- [Core] pgvector: https://github.com/pgvector/pgvector
- [Core] MTEB embedding leaderboard: https://huggingface.co/spaces/mteb/leaderboard
- [Core] Ragas docs: https://docs.ragas.io
- [Optional] Building and Evaluating Advanced RAG (DeepLearning.AI): https://www.deeplearning.ai/short-courses/building-evaluating-advanced-rag/
- [Optional, video search] Hamel Husain on evaluating RAG: https://www.youtube.com/results?search_query=Hamel+Husain+evaluating+RAG
Interview check: why hybrid search; choosing chunk size and embedding model; diagnosing retrieval vs generation failures; scaling to 100x documents.

## Phase 3 (Weeks 4-5): Agents, tools, security
Build: LangGraph agent with mock flight, hotel and weather tools, approval node before booking, checkpointing, failure handling, injection tests, tracing.
- [Core] Building effective agents (Anthropic): https://www.anthropic.com/engineering/building-effective-agents
- [Core] LangGraph docs: https://langchain-ai.github.io/langgraph/
- [Core] LLM Powered Autonomous Agents (Lilian Weng): https://lilianweng.github.io/posts/2023-06-23-agent/
- [Core] OWASP Top 10 for LLM Applications: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- [Core] Prompt injection series (Simon Willison): https://simonwillison.net/series/prompt-injection/
- [Optional] Model Context Protocol docs: https://modelcontextprotocol.io
- [Optional] AI Agents in LangGraph (DeepLearning.AI): https://www.deeplearning.ai/short-courses/ai-agents-in-langgraph/
- [Optional, video search] LangGraph human-in-the-loop tutorial: https://www.youtube.com/results?search_query=LangChain+LangGraph+human+in+the+loop+tutorial
Interview check: workflow vs agent; tool failure recovery; prompt injection defenses; checkpointing.

## Phase 4 (Weeks 6-7): CI evals, serving, observability, cloud
Build: Docker, GitHub Actions with eval gates, tracing and cost dashboard, caching, rate limiting, Locust load test, AWS deployment.
- [Core] Building a generative AI platform (Chip Huyen): https://huyenchip.com/2024/07/25/genai-platform.html
- [Core] Docker get started: https://docs.docker.com/get-started/
- [Core] GitHub Actions docs: https://docs.github.com/en/actions
- [Core] Langfuse docs: https://langfuse.com/docs
- [Core] Locust: https://locust.io
- [Core] Amazon Bedrock docs: https://docs.aws.amazon.com/bedrock/
- [Optional] vLLM docs: https://docs.vllm.ai
- [Optional] Efficiently Serving LLMs (DeepLearning.AI): https://www.deeplearning.ai/short-courses/efficiently-serving-llms/
- [Optional] Automated Testing for LLMOps (DeepLearning.AI): https://www.deeplearning.ai/short-courses/automated-testing-llmops/
Interview check: gating changes in CI; finding latency; controlling cost; what breaks at 100x.

## Phase 5 (Weeks 8+): Fine-tuning, distillation, inference
Build: teacher-labeled dataset, LoRA fine-tune of a 1B to 3B model, comparison table (quality, cost, latency), vLLM or Ollama serving, optional DPO.
- [Core] Optimizing LLM accuracy (OpenAI): https://platform.openai.com/docs/guides/optimizing-llm-accuracy
- [Core] LoRA: https://arxiv.org/abs/2106.09685
- [Core] QLoRA: https://arxiv.org/abs/2305.14314
- [Core] PEFT docs: https://huggingface.co/docs/peft
- [Core] TRL docs: https://huggingface.co/docs/trl
- [Optional] Distilling the Knowledge in a Neural Network: https://arxiv.org/abs/1503.02531
- [Optional] DPO paper: https://arxiv.org/abs/2305.18290
- [Optional] PagedAttention paper (vLLM): https://arxiv.org/abs/2309.06180
- [Optional] Unsloth docs: https://docs.unsloth.ai
Interview check: when fine-tuning is right; what LoRA changes and what rank controls; avoiding test-set leakage; serving at 1,000 requests per second.

## Phase 6 (Weeks 10+): Hardening and breadth
Build any of: choice-justification doc, context engineering, online evals and A/B test, guardrails and PII redaction, MCP server, multimodal or multilingual extension, ingestion at scale.
- [Core] Microsoft Presidio: https://microsoft.github.io/presidio/
- [Core] Judging LLM-as-a-Judge with MT-Bench: https://arxiv.org/abs/2306.05685
- [Core] Model Context Protocol docs: https://modelcontextprotocol.io
- [Optional] Guardrails AI docs: https://www.guardrailsai.com/docs
- [Optional] Quality and Safety for LLM Applications (DeepLearning.AI): https://www.deeplearning.ai/short-courses/quality-safety-llm-applications/
- [Optional, video search] A/B testing for ML systems: https://www.youtube.com/results?search_query=A%2FB+testing+machine+learning+models+online+evaluation
Interview check: trusting an LLM judge; safe A/B tests; PII in logs; MCP vs plain function calls.

---

## Session starter prompts

**Start a phase:**
"Read docs/LEARNING_GUIDE.md and docs/project-brief.md. We are starting Phase N. Follow the working protocol: give me the study summary and quiz questions first, then plan, then build."

**Resume:**
"Read notes/ and docs/LEARNING_GUIDE.md. Tell me which step of Phase N we are on and what is left, then continue with the working protocol."

**Interview practice:**
"Ask me the Interview check questions for Phase N one at a time. Wait for my answer, then critique precision, structure and trade-offs."
