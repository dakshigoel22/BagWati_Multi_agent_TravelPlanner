"""Run the 12 test cases through the graph, judge each, save JSON, print a summary.

    python -m src.evaluation.run_eval [--ids 1 2 3] [--out data/eval.json]
Resumable: ids already in --out are skipped. Needs GROQ_API_KEY and GEMINI_API_KEY.
"""
import argparse
import asyncio
import json
import uuid
from collections import defaultdict
from json import loads
from pathlib import Path
from statistics import mean

from src import config
from src.evaluation.judge import judge
from src.graph import build_graph
from src.mcp_tools.client import load_mcp_tools
from src.memory.store import open_memory
from src.observability import run_config, setup_tracing
from src.schemas import AppState

TEST_CASES = loads((Path(__file__).parent / "test_cases.json").read_text())


def print_summary(results: dict) -> None:
    by_cat = defaultdict(list)
    for r in results.values():
        by_cat[r["category"]].append(r["score"])
    print(f"{'CATEGORY':<24}{'N':>3}{'MIN':>6}{'MAX':>6}{'AVG':>7}")
    for cat, s in by_cat.items():
        print(f"{cat:<24}{len(s):>3}{min(s):>6}{max(s):>6}{mean(s):>7.2f}")
    print(f"\nOverall: {mean(r['score'] for r in results.values()):.2f} / 5  ({len(results)} of {len(TEST_CASES)} run)")

async def main(ids, out: Path) -> None:
    setup_tracing()
    results = {int(k): v for k, v in json.loads(out.read_text()).items()} if out.exists() else {}
    tools = await load_mcp_tools()
    async with open_memory() as (checkpointer, store):
        app = build_graph(tools, checkpointer, store)
        for t in TEST_CASES:
            if (ids and t["id"] not in ids) or t["id"] in results:
                continue
            try:
                # memory tests share one thread; all others get a fresh one
                thread = "eval-memory" if t["category"] == "memory" else f"eval-{t['id']}-{uuid.uuid4().hex[:6]}"
                res = await app.ainvoke(AppState(goal=t["goal"]), config=run_config(thread, test_id=t["id"]))
                output = res.get("final_output") or ""
                v = await judge(t["goal"], output)
                results[t["id"]] = {"id": t["id"], "category": t["category"], "goal": t["goal"], "output": output,
                                    "score": v.overall_score, "reasoning": v.reasoning,
                                    "criteria": {"goal_fulfillment": v.goal_fulfillment,
                                                 "factual_grounding": v.factual_grounding,
                                                 "ambiguity_handling": v.ambiguity_handling}}
                print(f"test {t['id']} [{t['category']}] -> {v.overall_score}/5")
            except Exception as e:  # a crash is a result too (see P5 test 3)
                print(f"test {t['id']} FAILED: {type(e).__name__}: {str(e)[:150]}")
            out.write_text(json.dumps(results, indent=2))
    if results:
        print_summary(results)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", type=int, nargs="*")
    ap.add_argument("--out", type=Path, default=config.DATA_DIR / "eval.json")
    a = ap.parse_args()
    asyncio.run(main(set(a.ids or []), a.out))
