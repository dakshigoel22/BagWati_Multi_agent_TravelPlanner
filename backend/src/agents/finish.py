"""Finish node: synthesise executor outputs into the final answer."""
from src.agents.prompts import FINISH_PROMPT
from src.llm import reasoning_llm
from src.schemas import AppState


async def finish_node(state: AppState) -> dict:
    parts = "\n\n".join(f"[{t.assigned_to}]{t.description}\n{t.result}" for t in state.completed_tasks)
    resp = await reasoning_llm().ainvoke([
        {"role": "system", "content": FINISH_PROMPT},
        {"role": "user", "content": f"Goal:{state.goal}\n\nOutputs:\n{parts}"}])
    return {"final_output": resp.content}
