# NVIDIA-Certified Professional: Agentic AI (NCP-AAI) — Study Notes & Hands-On Labs

Comprehensive, exam-aligned study notes, reading syntheses, NVIDIA platform deep-dives, and production-grade hands-on labs based on the official [NVIDIA-Certified Professional: Agentic AI Exam Study Guide](./nvt-study-guide-new-agentic-ai-cert-exam-4230000.pdf).

---

## Exam Domains & Weights

| # | Domain | Exam Weight | Sub-Objectives |
| :-: | :--- | :-: | :-: |
| 01 | [Agent Architecture and Design](./01-agent-architecture-and-design/README.md) | 15% | 1.1–1.8 |
| 02 | [Agent Development](./02-agent-development/README.md) | 15% | 2.1–2.6 |
| 03 | [Evaluation and Tuning](./03-evaluation-and-tuning/README.md) | 13% | 3.1–3.5 |
| 04 | [Deployment and Scaling](./04-deployment-and-scaling/README.md) | 5% | 4.1–4.5 |
| 05 | [Cognition, Planning, and Memory](./05-cognition-planning-and-memory/README.md) | 10% | 5.1–5.5 |
| 06 | [Knowledge Integration and Data Handling](./06-knowledge-integration-and-data/README.md) | 10% | 6.1–6.5 |
| 07 | [NVIDIA Platform Implementation](./07-nvidia-platform-implementation/README.md) | 7% | 7.1–7.5 |
| 08 | [Run, Monitor, and Maintain](./08-run-monitor-and-maintain/README.md) | 7% | 8.1–8.5 |
| 09 | [Safety, Ethics, and Compliance](./09-safety-ethics-and-compliance/README.md) | 5% | 9.1–9.5 |
| 10 | [Human-AI Interaction and Oversight](./10-human-ai-interaction-oversight/README.md) | 5% | 10.1–10.4 |
| — | [Capstone Project](./capstone/README.md) | — | End-to-End |

> **Note:** The official study guide lists weights summing to 92% across the 10 domains; Domains 1, 2, 3, 5, and 6 account for the largest share (63% combined).

---

## Methodology: How Notes & Readings Were Scraped and Synthesized

This repository was constructed directly from the official study guide PDF using a four-stage pipeline:

1. **PDF Hyperlink Extraction (`references/reading-index.md`)**  
   All ~90 embedded hyperlink annotations (`/URI` entries across compressed PDF object streams on pages 4–13 of `nvt-study-guide-new-agentic-ai-cert-exam-4230000.pdf`) were extracted programmatically page-by-page and mapped to their exact exam domains and NVIDIA DLI courses in [references/reading-index.md](./references/reading-index.md).
2. **Source-Centric Reading Scraping & Synthesis (`readings/reading-synthesis.md`)**  
   For each domain, the linked Suggested Readings—spanning NVIDIA Developer Blogs, official NVIDIA documentation (NIM, NeMo Agent Toolkit, NeMo Guardrails, NeMo Curator, NeMo RL, TensorRT-LLM, Triton, cuVS/CAGRA, GPU Operator/DCGM), arXiv papers, Azure Architecture Center patterns, Ragas docs, and regulatory standards (EU AI Act, FDA SaMD/PCCP)—were researched and distilled into source-by-source summaries tagged with the specific exam objectives (`X.Y`) each source informs.
3. **Topic-Centric Structured Notes (`notes/X.Y-*.md`)**  
   Every sub-objective (`1.1` through `10.4`) was then synthesized into a standalone revision guide combining:
   - Core agentic AI theory, design patterns, trade-offs, and Mermaid architecture diagrams
   - **NVIDIA Point of View (Exam Focus)** mapping concepts directly to NVIDIA's hardware and software stack
   - Distilled technical insights from the domain's Suggested Readings
   - Production pitfalls and NCP-AAI exam scenario traps
4. **Guided Assessment Katas & Quizzes (`hands-on/` & `quiz.md`)**  
   Hands-on labs follow the **Guided Assessment Kata** format (`CHALLENGE.md` + `starter/` with focused `# TODO`s + automated `tests/test_lab.py` + verified `solution/`), paired with scenario-based `quiz.md` self-checks for every domain.

---

## Repository Conventions

Each domain folder (`01-*` through `10-*`) follows a uniform structure:

- `README.md` — Domain overview, objective list, and resource links.
- `notes/X.Y-*.md` — **Topic-centric** structured study notes (Core Theory, Design Patterns, **NVIDIA Point of View**, Reading Takeaways, Production Pitfalls, Hands-On links).
- **Everyday analogies** — Use a familiar setting, a mapping from each concept to that setting, and a concise takeaway; keep the same pattern across modules.
- `readings/reading-synthesis.md` — **Source-centric** distilled summaries of every Suggested Reading URL from the PDF, tagged with the exam objectives each reading informs.
- `hands-on/` — Guided Assessment Kata labs (`CHALLENGE.md`, `starter/`, `tests/`, `solution/`) plus production Kubernetes, Triton, NeMo Guardrails, and NeMo Agent Toolkit configs.
- `quiz.md` — Exam-style scenario questions with detailed rationales.

---

## Local Environment Setup

This repo uses [`uv`](https://docs.astral.sh/uv/) for fast, reproducible Python environments and NVIDIA's hosted **NIM API** (`build.nvidia.com`).

1. **Get a free NVIDIA API key** from [build.nvidia.com](https://build.nvidia.com/) (click any NIM model such as `nvidia/llama-3.1-nemotron-70b-instruct` → *Get API Key*).
2. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and set NVIDIA_API_KEY=nvapi-...
   ```
3. **Sync dependencies**:
   ```bash
   uv sync
   ```
4. **Verify NIM connectivity**:
   ```bash
   uv run python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Key loaded:', bool(os.getenv('NVIDIA_API_KEY')))"
   ```
5. **Run any Assessment Kata test suite** (defaults to grading `starter/`; pass `LAB_TARGET=solution` to verify the reference solution):
   ```bash
   python3 -m unittest discover -s 01-agent-architecture-and-design/hands-on/lab-01-react-from-scratch/tests -v
   ```
