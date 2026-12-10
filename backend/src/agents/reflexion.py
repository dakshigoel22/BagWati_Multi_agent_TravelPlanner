"""Reflexion loop for the destination executor: act -> LLM evaluator -> verbal reflection -> retry."""
from src.agents.prompts import EVALUATOR_PROMPT, REFLECTION_PROMPT
from src.llm import reasoning_llm
from src.observability import traceable
from src.schemas import AppState, Evaluation, Task, TaskStatus

MAX_ATTEMPTS = 2


@traceable(name="reflexion_evaluator")
async def evaluate_output(goal: str, output: str) -> Evaluation:
    messages = [{"role": "system", "content": EVALUATOR_PROMPT},
                {"role": "user", "content": f"Goal: {goal}\n\nResult: {output}"}]
    return await reasoning_llm().with_structured_output(Evaluation).ainvoke(messages)


def make_destination_node(destination_agent):
    @traceable(name="destination_node_reflexion")
    async def destination_node(state: AppState) -> dict:
        goal, reflection, output = state.goal, "", ""
        for attempt in range(MAX_ATTEMPTS):
            msg = f"Research the destination: {goal}"
            if reflection:
                msg += f"\n\nReflection from the last attempt (improve on this): {reflection}"
            resp = await destination_agent.ainvoke({"messages": [{"role": "user", "content": msg}]})
            output = resp["messages"][-1].content
            try:
                ev = await evaluate_output(goal, output)
            except Exception as e:
                print(f"[reflexion] evaluator failed ({type(e).__name__}); keeping current output")
                break
            print(f"[attempt {attempt + 1}] score={ev.score:.2f} passed={ev.passed}")
            if ev.passed:
                break
            refl = await reasoning_llm().ainvoke([
                {"role": "system", "content": REFLECTION_PROMPT},
                {"role": "user", "content": f"Goal: {goal}\nYour result:\n{output}\nEvaluator critique: {ev.critique}"}])
            reflection = refl.content
        task = Task(id=len(state.completed_tasks) + 1, description="destination research (reflexion, grounded)",
                    assigned_to="destination", status=TaskStatus.COMPLETED, result=output)
        return {"completed_tasks": state.completed_tasks + [task]}

    return destination_node
