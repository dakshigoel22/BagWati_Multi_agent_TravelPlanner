"""Planner: decompose the goal into ordered tasks; fall back to a fixed plan if structured output is refused."""
from src.agents.prompts import PLANNER_PROMPT
from src.llm import reasoning_llm
from src.observability import traceable
from src.schemas import AppState, Plan, Task


@traceable(name="planner_node")
async def planner_node(state: AppState) -> dict:
    messages = [{"role": "system", "content": PLANNER_PROMPT},
                {"role": "user", "content": f"Create a step-by-step plan for this goal:\n{state.goal}"}]
    try:
        plan = await reasoning_llm().with_structured_output(Plan).ainvoke(messages)
    except Exception as e:  # e.g. model refuses contradictory requests in plain text
        print(f"[planner] structured output failed ({type(e).__name__}); using fallback plan")
        plan = Plan(tasks=[
            Task(id=1, description="Research the destination and note any problems with the request", assigned_to="destination"),
            Task(id=2, description="Check budget feasibility and entry requirements; flag any contradictions", assigned_to="logistics"),
        ])
    return {"plan": plan}
