# BagWati – Multi-Agent Travel Planner

Planner → Destination researcher (with Reflexion) → Logistics (budget / visa) → Final synthesis, built with
LangGraph, Groq models and MCP tools. Refactored from the P5 notebook (`notebooks/`).

## Diagrams
Made with [Archify](https://github.com/tt-a1i/archify). Sources (`*.json`) and interactive versions (`*.html`) are in `docs/diagrams/`.

**Architecture**

![BagWati architecture](docs/diagrams/architecture.svg)

**`/plan` request sequence**

![BagWati sequence diagram](docs/diagrams/sequence.svg)

## Layout
```
backend/
  src/
    config.py  llm.py  schemas.py  graph.py  observability.py     shared modules
    api/              main.py (FastAPI app)
    agents/           prompts · executors · planner · reflexion · logistics · finish
    mcp_tools/        server.py (3 MCP tools) · client.py
    memory/           store.py (SQLite checkpointer, optional Postgres) · tools.py
    perception/       pipeline.py (text / image -> TravelPlan, clean & filter helpers)
    evaluation/       test_cases.json · judge.py · run_eval.py
  tests/              offline smoke tests
  requirements.txt · .env.example · pytest.ini
frontend/assets/      images for the future UI
docs/PLAN.md          execution plan
notebooks/            original P1–P5 notebooks
```

## Run
Needs Python 3.10+.
```bash
python3.11 -m venv .venv && source .venv/bin/activate     # or: uv venv --python 3.11
cd backend
pip install -r requirements.txt
cp .env.example .env        # set GROQ_API_KEY (LANGSMITH_API_KEY optional)

pytest -q tests                                  # offline checks, no keys needed
uvicorn src.api.main:app --port 8000                 # API; interactive docs at http://127.0.0.1:8000/docs
```
Try it:
```bash
curl localhost:8000/health
curl -X POST localhost:8000/plan -H 'content-type: application/json' \
  -d '{"goal":"Plan 3 days in Kyoto for an Indian traveller, mid-range budget"}'
```
A `/plan` call takes ~1–3 min (several LLM calls, rate-limited to stay under Groq free-tier limits).

Endpoints: `GET /health` · `POST /plan` · `POST /perceive/text` (form field `text`) · `POST /perceive/image` (file upload).

**MCP server**: by default the API spawns it over stdio. To run it separately:
`python -m src.mcp_tools.server` and set `MCP_URL=http://127.0.0.1:8002/mcp`.

**Offline eval** (needs `GEMINI_API_KEY` too): `python -m src.evaluation.run_eval --ids 1 2 3` → `data/eval.json`.

**Long-term memory** is optional: set `PG_CONN` (Postgres + pgvector) and install the commented packages in
`requirements.txt`. As in P5, the memory tools (`memory/tools.py`) exist but aren't attached to any agent in the graph.
