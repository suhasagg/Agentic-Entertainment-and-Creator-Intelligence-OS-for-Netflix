"""Native LangGraph persistent checkpoints, isolated by per-attempt ID."""
import os, sqlite3
from contextlib import contextmanager
from . import store

@contextmanager
def checkpoint():
    dsn=os.getenv("DATABASE_URL")
    if dsn:
        from langgraph.checkpoint.postgres import PostgresSaver
        with PostgresSaver.from_conn_string(dsn) as cp:
            cp.setup()
            yield cp
    else:
        from langgraph.checkpoint.sqlite import SqliteSaver
        with SqliteSaver.from_conn_string(str(store.ROOT/"graph-checkpoints.sqlite3")) as cp:
            yield cp

def plan(brief,memory,attempt):
    from .agents import build
    with checkpoint() as cp:
        graph=build(checkpointer=cp)
        return graph.invoke({"brief":brief,"memory":memory,"repair":0,"trace":[]},{"recursion_limit":40,"configurable":{"thread_id":attempt}})
