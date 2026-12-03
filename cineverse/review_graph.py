"""Native LangGraph human interrupt; SQL remains the authorization source."""
from typing_extensions import TypedDict
from langgraph.graph import StateGraph,START,END
from langgraph.types import interrupt,Command
from .checkpoints import checkpoint

class State(TypedDict,total=False):
    project:str
    revision:int
    plan_digest:str
    decision:dict

def graph(cp):
    def wait(s):
        answer=interrupt({"project":s["project"],"revision":s["revision"],"plan_digest":s["plan_digest"],"requirements":["Review exact plan","Confirm rights before approval"]})
        if not isinstance(answer,dict) or answer.get("revision")!=s["revision"] or not isinstance(answer.get("approve"),bool):
            raise ValueError("Invalid review decision")
        if answer["approve"] and answer.get("rights_confirmed") is not True: raise ValueError("Rights confirmation required")
        return {"decision":answer}
    g=StateGraph(State)
    g.add_node("human_review",wait);g.add_edge(START,"human_review");g.add_edge("human_review",END)
    return g.compile(checkpointer=cp)

def config(p,rev,digest):
    return {"configurable":{"thread_id":f"review:{p}:{rev}:{digest}"}}

def digest(plan):
    import hashlib,json
    return hashlib.sha256(json.dumps(plan,sort_keys=True,separators=(",",":")).encode()).hexdigest()

def prepare(p,rev,plan):
    d=digest(plan)
    with checkpoint() as cp:
        g=graph(cp);cfg=config(p,rev,d)
        snapshot=g.get_state(cfg)
        if not snapshot.values:
            g.invoke({"project":p,"revision":rev,"plan_digest":d},cfg)
        return d

def decide(p,rev,plan,decision):
    d=prepare(p,rev,plan)
    with checkpoint() as cp:
        g=graph(cp);cfg=config(p,rev,d)
        snapshot=g.get_state(cfg)
        # Reconcile a previously committed checkpoint if SQL transaction failed.
        existing=snapshot.values.get("decision")
        if existing is not None:
            if existing!=decision: raise ValueError("Conflicting checkpoint decision")
            return existing
        out=g.invoke(Command(resume=decision),cfg)
        if out.get("decision")!=decision: raise ValueError("Review did not finish")
        return out["decision"]
