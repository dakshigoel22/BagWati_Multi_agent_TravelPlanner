"""FastAPI wrapper. Run:  uvicorn src.api.main:app --port 8000   (docs at /docs)"""
import tempfile
import uuid
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from src.perception import pipeline as perception
from src.graph import build_graph
from src.mcp_tools.client import load_mcp_tools
from src.memory.store import open_memory
from src.observability import run_config, setup_tracing
from src.schemas import AppState, Task, TravelPlan


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.tracing = setup_tracing()
    tools = await load_mcp_tools()
    async with open_memory() as (checkpointer, store):
        app.state.tools = list(tools)
        app.state.graph = build_graph(tools, checkpointer, store)
        yield


app = FastAPI(title="BagWati Travel Planner", lifespan=lifespan)


class PlanRequest(BaseModel):
    goal: str = Field(min_length=3, max_length=1500, examples=["Plan 3 days in Kyoto for an Indian traveller, mid-range budget"])
    user_id: Optional[str] = None
    thread_id: Optional[str] = Field(None, description="Reuse to continue a conversation; default = fresh thread")


class PlanResponse(BaseModel):
    thread_id: str
    answer: str
    plan: List[Task]
    executor_outputs: List[Task]


@app.get("/health")
def health():
    return {"status": "ok", "mcp_tools": app.state.tools, "tracing": app.state.tracing}


@app.post("/plan", response_model=PlanResponse)
async def plan(req: PlanRequest):
    thread = req.thread_id or f"api-{uuid.uuid4().hex[:8]}"
    try:
        res = await app.state.graph.ainvoke(AppState(goal=req.goal, user_id=req.user_id),
                                            config=run_config(thread, run_name="bagwati_api"))
    except Exception as e:
        raise HTTPException(502 if "429" in str(e) else 500, f"{type(e).__name__}: {str(e)[:300]}")
    p = res.get("plan")
    return PlanResponse(thread_id=thread, answer=res.get("final_output") or "",
                        plan=p.tasks if p else [], executor_outputs=res.get("completed_tasks", []))


@app.post("/perceive/text", response_model=Optional[TravelPlan])
def perceive_text(text: str = Form(...)):
    """Structured extraction only (no agents). Returns null if the input is rejected by the filter."""
    return perception.perceive_text(text)


@app.post("/perceive/image", response_model=TravelPlan)
def perceive_image(file: UploadFile = File(...), note: str = Form("")):
    with tempfile.NamedTemporaryFile(suffix=".img") as f:
        f.write(file.file.read())
        f.flush()
        try:
            return perception.perceive_image(f.name, note)
        except ValueError as e:
            raise HTTPException(422, str(e))
