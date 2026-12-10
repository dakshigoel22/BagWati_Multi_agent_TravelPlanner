"""LangSmith tracing. No key -> tracing stays off and `traceable` is a harmless no-op."""
import os

from langsmith import traceable  # re-exported so modules import from one place

from src.config import LANGSMITH_API_KEY, LANGSMITH_PROJECT

__all__ = ["traceable", "setup_tracing", "run_config"]


def setup_tracing() -> bool:
    if not LANGSMITH_API_KEY:
        return False
    os.environ.update(
        LANGSMITH_TRACING="true",
        LANGSMITH_API_KEY=LANGSMITH_API_KEY,
        LANGSMITH_PROJECT=LANGSMITH_PROJECT,
    )
    return True


def run_config(thread_id: str, run_name: str = "bagwati_multi_agent_v2", **metadata) -> dict:
    """LangGraph run config: thread for the checkpointer + trace labels."""
    return {
        "configurable": {"thread_id": thread_id},
        "run_name": run_name,
        "tags": ["multi-agent", "reflexion", "v2"],
        "metadata": metadata,
    }
