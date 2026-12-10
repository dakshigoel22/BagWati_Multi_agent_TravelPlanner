"""Offline LLM-as-judge (Gemini) scoring a system output against the user request."""
from pathlib import Path

from src.llm import judge_llm
from src.observability import traceable
from src.schemas import JudgeResult

JUDGE_PROMPT = (Path(__file__).parent / "judge_prompt.txt").read_text()


@traceable(name="llm_judge")
async def judge(user_request: str, system_output: str) -> JudgeResult:
    return await judge_llm().with_structured_output(JudgeResult).ainvoke([
        {"role": "system", "content": JUDGE_PROMPT},
        {"role": "user", "content": f"User request: {user_request}\n\n System output: {system_output}"}])
