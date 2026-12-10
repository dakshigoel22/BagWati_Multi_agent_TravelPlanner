"""MCP server exposing the travel tools.

Run standalone:  python -m src.mcp_tools.server [streamable-http|stdio]
"""
import json
import sys
from typing import Any

import requests
from ddgs import DDGS
from mcp.server.fastmcp import FastMCP

from src.config import MCP_HOST, MCP_PORT

mcp = FastMCP("travel-tools", host=MCP_HOST, port=MCP_PORT)


def _web_search(query: str) -> list:
    with DDGS() as ddgs:
        return ddgs.text(query, max_results=2)


def _summarise(results: list) -> str:
    return "\n".join(f"- {r['title']}: {r['body'][:200]}" for r in results)


@mcp.tool()
def search_destination_info(destination: str, interest: str = "top attractions") -> str:
    """Search the web for current travel information.

    Args:
        destination: city or place name
        interest: what to look up, e.g. "top attractions", "local food", "best time to visit"
    """
    try:
        results = _web_search(f"{interest} in {destination} travel guide")
        if not results:
            return f"No web results found for {destination}."
        return f"Destination info for {destination}:\n{_summarise(results)}"
    except Exception as e:
        return f"Web Search Failed: {e}"


@mcp.tool()
def calculate_trip_budget(daily_costs: Any, num_travelers: Any = 1, stated_budget: Any = None,
                          target_currency: str = "USD") -> str:
    """Calculate total, per-day and per-person trip cost; optionally convert currency and check a budget.

    Args:
        daily_costs: Per-day cost in USD as a JSON array of numbers, e.g. [75, 100, 50].
        num_travelers: Integer number of travelers.
        stated_budget: The user's total budget in USD to compare against.
        target_currency: 3-letter currency code to convert the total to, e.g. "EUR".
    """
    try:
        # models often send malformed args; normalise them
        if isinstance(daily_costs, str):
            daily_costs = json.loads(daily_costs)
        if isinstance(daily_costs, dict):  # whole argument set packed into one field
            packed = daily_costs
            daily_costs = packed.get("daily_costs", [])
            num_travelers = packed.get("num_travelers", num_travelers)
            stated_budget = packed.get("stated_budget", stated_budget)
            target_currency = packed.get("target_currency", target_currency)
        if not isinstance(daily_costs, list):
            daily_costs = [daily_costs]
        daily_costs = [float(x) for x in daily_costs]
        num_travelers = int(num_travelers or 1)
        stated_budget = float(stated_budget) if stated_budget not in (None, "", "null") else None
        target_currency = str(target_currency or "USD").upper()
        if not daily_costs:
            return "No daily costs provided."

        days = len(daily_costs)
        total = sum(daily_costs) * num_travelers
        lines = [
            f"Trip length: {days} days",
            f"Total cost: ${total:,.2f} USD",
            f"Per day cost: ${total / days:,.2f} USD",
            f"Per person cost: ${total / num_travelers:,.2f} USD",
        ]
        if target_currency != "USD":
            try:
                conv = requests.get("https://api.frankfurter.app/latest",
                                    params={"from": "USD", "to": target_currency, "amount": total},
                                    timeout=10).json()
                lines.append(f"Converted to {target_currency}: {conv['rates'][target_currency]:,.2f}")
            except Exception as e:
                lines.append(f"Currency conversion failed: {e}")
        if stated_budget is not None:
            lines.append(f"Fits the budget of ${stated_budget:,.2f}" if total <= stated_budget
                         else f"Over the budget of ${stated_budget:,.2f} by ${total - stated_budget:,.2f}")
        return "\n".join(lines)
    except Exception as e:
        return f"Budget calculation failed: {e}"


@mcp.tool()
def get_travel_requirements(destination: str, nationality: str) -> str:
    """Look up visa, entry and vaccination requirements for a nationality visiting a destination.

    Args:
        destination: Country, e.g. "Iceland"
        nationality: Traveller nationality, e.g. "Indian"
    """
    try:
        results = _web_search(f"visa and entry requirements for {nationality} citizens in {destination}")
        if not results:
            return f"No requirement information found for {destination}."
        return f"Visa and entry requirements for {nationality} citizens in {destination}:\n{_summarise(results)}"
    except Exception as e:
        return f"Requirement Search Failed: {e}"


if __name__ == "__main__":
    mcp.run(transport=sys.argv[1] if len(sys.argv) > 1 else "streamable-http")
