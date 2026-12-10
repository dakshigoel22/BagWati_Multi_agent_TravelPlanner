"""Logistics node + finish (synthesis) node."""
from src.observability import traceable
from src.schemas import AppState, TaskStatus


def make_logistics_node(logistics_agent):
    @traceable(name="logistics_node")
    async def logistics_node(state: AppState) -> dict:
        done = []
        for task in state.plan.tasks:
            if task.assigned_to == "logistics":
                resp = await logistics_agent.ainvoke({"messages": [
                    {"role": "user", "content": f"{task.description}. Find the trip logistics for this goal: {state.goal}"}]})
                task.result = resp["messages"][-1].content
                task.status = TaskStatus.COMPLETED
                done.append(task)
        return {"completed_tasks": state.completed_tasks + done}

    return logistics_node
