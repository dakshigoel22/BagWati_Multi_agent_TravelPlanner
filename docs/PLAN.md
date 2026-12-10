# Execution plan

1. **Extract** (done) – take only live P5 code; the final graph is the "v2" system (planner fallback + grounded
   destination prompt + reflexion). Commented-out experiments (single agent, orchestrator pattern) were dropped;
   they remain in `notebooks/`.
2. **Split by concern** (done) – schemas, perception, MCP tools, agents, memory, graph, observability, evaluation.
3. **API** (done) – FastAPI lifespan builds the graph once (MCP tools + SQLite checkpointer); `/plan` per request.
4. **Verify**
   - [x] `pytest tests` – tools, filters, schemas (offline)
   - [x] API boots, MCP tools load over stdio, `/health` lists 3 tools
   - [ ] **You:** set `GROQ_API_KEY`, call `/plan` with the Kyoto example – first real end-to-end run (not done here: no key)
   - [ ] `/perceive/text` and `/perceive/image` with a real input
   - [ ] `python -m src.evaluation.run_eval` and compare with P5 `fixed_eval.json` scores
5. **Later** – attach memory tools to an agent (needs Postgres), auth/rate-limit on the API, Dockerfile, async job
   endpoint (runs are slow), stream progress.
