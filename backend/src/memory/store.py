"""Short-term memory (SQLite checkpointer, per thread) and optional long-term memory (Postgres+pgvector store)."""
from contextlib import AsyncExitStack, asynccontextmanager

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from src import config


@asynccontextmanager
async def open_memory():
    """Yield (checkpointer, store). store is None unless PG_CONN is set."""
    async with AsyncExitStack() as stack:
        checkpointer = await stack.enter_async_context(AsyncSqliteSaver.from_conn_string(config.CHECKPOINT_DB))
        store = None
        if config.PG_CONN:
            from langgraph.store.postgres.aio import AsyncPostgresStore
            from langchain_huggingface import HuggingFaceEmbeddings

            embed = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
            store = await stack.enter_async_context(
                AsyncPostgresStore.from_conn_string(config.PG_CONN, index={"dims": 384, "embed": embed, "fields": ["name"]}))
            await store.setup()
        yield checkpointer, store
