"""Assemble the multi-agent graph: START -> planner -> destination(reflexion) -> logistics -> finish -> END."""
from langgraph.graph import END, START, StateGraph

from src.agents.executors import build_executors
from src.agents.finish import finish_node
from src.agents.logistics import make_logistics_node
from src.agents.planner import planner_node
from src.agents.reflexion import make_destination_node
from src.schemas import AppState


def build_graph(tools: dict, checkpointer=None, store=None):
    destination_agent, logistics_agent = build_executors(tools)
    g = StateGraph(AppState)
    g.add_node("planner", planner_node)
    g.add_node("destination", make_destination_node(destination_agent))
    g.add_node("logistics", make_logistics_node(logistics_agent))
    g.add_node("finish", finish_node)
    g.add_edge(START, "planner")
    g.add_edge("planner", "destination")
    g.add_edge("destination", "logistics")
    g.add_edge("logistics", "finish")
    g.add_edge("finish", END)
    return g.compile(checkpointer=checkpointer, store=store)
