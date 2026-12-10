"""Long-term memory tools (save/get/search a traveller's durable facts).

Note: as in the P5 notebook these are defined but NOT wired into the multi-agent graph
(only the single-agent experiment used them). Pass them to an agent's `tools=` to enable.
"""
from langchain.tools import tool


def make_memory_tools(store) -> list:
    ns = lambda user_id: ("travellers", user_id)  # noqa: E731

    @tool
    async def save_memory(user_id: str, key: str, value: str) -> str:
        """Save a DURABLE fact about a traveller (name, nationality, budget style, diet, hard constraints).
        Not for trip-specific details like dates.

        Args:
            user_id: unique traveller id
            key: short label, e.g. "profile", "preferences", "constraints"
            value: the fact in plain text
        """
        try:
            await store.aput(ns(user_id), key, {"name": value})
            return f"Memory '{key}' for '{user_id}' saved."
        except Exception as e:
            return f"Memory Save Failed: {e}"

    @tool
    async def get_memory(user_id: str, key: str) -> str:
        """Retrieve one saved memory about a traveller by its exact key.

        Args:
            user_id: unique traveller id
            key: the key it was saved under
        """
        try:
            item = await store.aget(ns(user_id), key)
            if item is None:
                return f"No memory found for traveller '{user_id}' under key: {key}"
            return f"Memory '{key}' for '{user_id}': {item.value.get('name', item.value)}"
        except Exception as e:
            return f"Memory Retrieval Failed: {e}"

    @tool
    async def search_memories(user_id: str, query: str) -> str:
        """Search a traveller's saved memories by meaning, not exact key.

        Args:
            user_id: unique traveller id
            query: what to recall, in plain language
        """
        try:
            results = await store.asearch(ns(user_id), query=query, limit=3)
            if not results:
                return f"No matching memories for traveller '{user_id}'."
            return "\n".join(f"{r.key}: {r.value.get('name', r.value)}" for r in results)
        except Exception as e:
            return f"Failed to search memories: {e}"

    return [save_memory, get_memory, search_memories]
