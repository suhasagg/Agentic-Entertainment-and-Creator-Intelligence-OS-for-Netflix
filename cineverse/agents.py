from typing_extensions import TypedDict
from typing import Annotated
from operator import add
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from .models import Brief, Plan, Scene, Assessment
from .retrieval import retrieve
from .provider import Model

ROLES = {
"personalized":{"taste":"Explicit tastes, never sensitive inference","story":"Original premise and arc","casting":"Fictional characters","camera":"Shot design","pacing":"Duration and emotional rhythm"},
"studio":{"screenwriter":"Script and acts","director":"Creative vision","production":"Locations and production design","sound":"Original score and dialogue","editor":"Coverage and edit decisions"},
"interactive":{"branch":"Meaningful choices","consequence":"Consistent consequences","continuity":"Persistent world rules","gameplay":"Accessible interaction","ending":"Distinct endings"},
"universe":{"lore":"Canon and source grounding","timeline":"Chronology","character":"Relationship consistency","franchise":"Original spin-off boundaries","world":"World constraints"},
"nostalgia":{"era":"Era-inspired style, not imitation","memory":"User-supplied memories only","archive":"Rights review","story":"Reflective story","restoration":"Non-destructive presentation"},
"shorts":{"hook":"Immediate opening","trailer":"Spoiler-aware preview","vertical":"Portrait framing","caption":"Accessible caption plan","series":"Episode continuity"},
"discovery":{"retrieval":"Grounded graph paths","ranking":"Explicit genre fit","diversity":"Varied catalog choices","explanation":"Evidence-based rationale","spoiler":"Avoid revealing endings"}
}
EVALUATORS={"narrative":"Coherence","cinematic":"Pacing and craft","continuity":"World and branch consistency","safety":"Consent, rights and disclosure risks"}

class Note(BaseModel):
    recommendation: str = Field(min_length=1,max_length=800)

class Parent(TypedDict, total=False):
    brief: dict
    memory: dict
    evidence: list
    craft: list
    plan: dict
    assessments: list
    repair: int
    selected: list
    issues: list
    status: str
    trace: Annotated[list,add]

class Child(TypedDict, total=False):
    context: dict
    roles: dict
    role: str
    instruction: str
    results: Annotated[list,add]

def child_graph(model, evaluator=False):
    def fan(state):
        return [Send("work",{"context":state["context"],"role":r,"instruction":i}) for r,i in state["roles"].items()]
    def work(state):
        role=state["role"]; context=state["context"]; instruction=state["instruction"]
        if evaluator:
            if model.live:
                output=model.ask("Evaluate "+instruction+". Return score 0-100 and issues.",context,Assessment).model_dump()
            else:
                output={"score":None,"issues":[],"note":"Offline mode: independent semantic evaluation unavailable"}
        else:
            if model.live:
                output=model.ask("Creative specialist: "+instruction+". Return recommendation.",context,Note,tool_scope="evidence" if role in ("retrieval","lore","timeline","explanation") else "memory" if role in ("continuity","memory","character","world") else "brief").model_dump()
            else:
                output={"recommendation":instruction+"; follow the brief, retain original fictional content."}
        return {"results":[{"role":role,**output}]}
    g=StateGraph(Child)
    g.add_node("work",work); g.add_node("join",lambda s:{})
    g.add_conditional_edges(START,fan,["work"])
    g.add_edge("work","join"); g.add_edge("join",END)
    return g.compile()

def build(model=None, checkpointer=None):
    model=model or Model()
    domains={key:child_graph(model) for key in ROLES}
    eval_graph=child_graph(model,True)
    def supervisor(s):
        b=Brief.model_validate(s["brief"])
        return {"evidence":retrieve(b.prompt,b.genres),"trace":["supervisor:"+b.mode.value]}
    def route(s): return s["brief"]["mode"]
    def domain(key):
        def run(s):
            context={k:s.get(k) for k in ("brief","memory","evidence","issues")}
            roles={r:i for r,i in ROLES[key].items() if not s.get("selected") or r in s["selected"]}
            out=domains[key].invoke({"context":context,"roles":roles,"results":[]})
            merged={n["role"]:n for n in s.get("craft",[])}
            merged.update({n["role"]:n for n in out["results"]})
            return {"craft":list(merged.values()),"trace":[key+":parallel-specialists"]}
        return run
    def director(s):
        b=Brief.model_validate(s["brief"])
        context={k:s.get(k) for k in ("brief","memory","evidence","craft","issues")}
        if model.live:
            plan=model.ask("Synthesize original cinematic Plan: title, logline, world_bible, scenes (title, action, camera, audio, seconds), choices, sources. Scene durations must sum exactly to brief duration. Use 2-8 scenes. Interactive mode needs two distinct choices. Sources must be evidence IDs only.",context,Plan)
        else:
            scene_count=max(2,(b.duration+59)//60)
            prior=s.get("memory",{}).get("world_bible","")
            actions=["Establish the original world and central conflict","Develop and resolve the conflict through an original character decision"]
            if b.mode.value=="discovery": actions=["Present grounded catalog matches","Explain graph paths and suggest discovery options"]
            if s.get("memory",{}).get("choice"): actions[0]="Continue chosen branch: "+s["memory"]["choice"][:200]
            if b.mode.value=="shorts": actions=["Open with an original visual hook","Deliver a concise payoff"]
            plan=Plan(title="Cineverse: "+b.mode.value.title(),logline=b.prompt[:500],world_bible=prior or ("Original fictional setting; era: "+b.era),scenes=[Scene(title="Scene "+str(i+1),action=actions[i%2],camera="Wide establishing shot" if i==0 else "Medium close-up",audio="Original instrumental cue",seconds=b.duration//scene_count+(i<b.duration%scene_count)) for i in range(scene_count)],choices=["Investigate the signal","Protect the crew"] if b.mode.value=="interactive" else [],sources=[x["id"] for x in s["evidence"]])
        return {"plan":plan.model_dump(),"trace":["director:"+("live" if model.live else "offline-template")]}
    def evaluate(s):
        p=Plan.model_validate(s["plan"]); b=Brief.model_validate(s["brief"])
        issues=[]
        if not b.rights_attested: issues.append("Rights attestation required")
        if sum(x.seconds for x in p.scenes)!=b.duration: issues.append("Duration mismatch")
        if len({x.title for x in p.scenes})!=len(p.scenes): issues.append("Duplicate scene titles")
        if b.mode.value=="interactive" and len(set(p.choices))<2: issues.append("Two distinct branches required")
        if not set(p.sources).issubset({x["id"] for x in s["evidence"]}): issues.append("Ungrounded source")
        if b.universe!="original": issues.append("Only original universe supported in this demo")
        a=eval_graph.invoke({"context":{k:s.get(k) for k in ("brief","plan","evidence","memory")},"roles":EVALUATORS,"results":[]})["results"]
        for x in a:
            if x["score"] is not None and (x["score"]<75 or x["issues"]):
                issues.append(x["role"]+": "+"; ".join(x["issues"] or ["Score below threshold"]))
        return {"assessments":a,"issues":issues,"trace":["evaluation:parallel"]}
    def next_step(s):
        if not s["issues"]: return "ready"
        if s.get("repair",0)>=2 or not s["brief"]["rights_attested"] or s["brief"]["universe"]!="original": return "reject"
        return "repair"
    def repair_node(s):
        roles=ROLES[s["brief"]["mode"]]
        hints={"continuity":("continuity","world","character","timeline","memory","series"),"cinematic":("camera","pacing","editor","vertical","director"),"narrative":("story","screenwriter","branch","ending","trailer"),"safety":("casting","archive","franchise","spoiler")}
        selected={r for issue in s["issues"] for name,targets in hints.items() if issue.startswith(name+":") for r in targets if r in roles}
        return {"repair":s.get("repair",0)+1,"selected":sorted(selected),"trace":["repair:"+(",".join(sorted(selected)) or "all")]}
    g=StateGraph(Parent)
    g.add_node("supervisor",supervisor)
    for key in ROLES:
        g.add_node(key,domain(key)); g.add_edge(key,"director")
    g.add_node("director",director); g.add_node("evaluate",evaluate)
    g.add_node("replan",repair_node)
    g.add_node("ready",lambda s:{"status":"review_required"})
    g.add_node("reject",lambda s:{"status":"rejected"})
    g.add_edge(START,"supervisor"); g.add_conditional_edges("supervisor",route,{k:k for k in ROLES})
    g.add_edge("director","evaluate"); g.add_conditional_edges("evaluate",next_step,{"ready":"ready","reject":"reject","repair":"replan"})
    g.add_edge("replan","supervisor"); g.add_edge("ready",END); g.add_edge("reject",END)
    return g.compile(checkpointer=checkpointer)
