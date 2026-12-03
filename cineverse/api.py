import hashlib, hmac, json, os, uuid
from pathlib import Path
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import FileResponse
from .models import Brief, Review, Choice
from .checkpoints import plan as checkpoint_plan
from .review_graph import prepare as prepare_review, decide as checkpoint_review
from . import store
from .retrieval import retrieve

app=FastAPI(title="Cineverse Cinema Intelligence",version="0.1.0")
store.init()

def auth(authorization: str=Header(default="")):
    # Map provisioned random bearer secrets to isolated user IDs. Fail closed.
    tokens=json.loads(os.getenv("CINEVERSE_TOKENS","{}"))
    for owner,token in tokens.items():
        if token and hmac.compare_digest(authorization,"Bearer "+token):
            from .ops import quota
            quota(owner)
            return owner
    raise HTTPException(401,"Authentication required")

def row(db,p,owner):
    try: return store.get(db,p,owner)
    except KeyError: raise HTTPException(404,"Project not found")

@app.get("/")
def home(): return FileResponse(Path(__file__).parent/"static"/"index.html")

@app.get("/health")
def health(): return {"status":"ok"}

@app.post("/projects",status_code=201)
def create(b:Brief,owner:str=Depends(auth),idempotency_key:str=Header(min_length=8,max_length=100)):
    payload=b.model_dump(mode="json")
    digest=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
    with store.tx() as db:
        existing=db.execute("SELECT * FROM projects WHERE owner=? AND idem=?",(owner,idempotency_key)).fetchone()
        if existing:
            if existing["digest"]!=digest: raise HTTPException(409,"Idempotency key reused with different input")
            return store.unpack(dict(existing))
        p=uuid.uuid4().hex
        saved_taste=db.execute("SELECT payload FROM taste WHERE owner=?",(owner,)).fetchone()
        memory={"taste":json.loads(saved_taste["payload"])} if saved_taste else {}
        db.execute("INSERT INTO projects VALUES(?,?,?,?,?,?,?)",(p,owner,idempotency_key,digest,1,"draft",json.dumps({"brief":payload,"memory":memory})))
        store.audit(db,p,"created")
        return store.unpack(store.get(db,p,owner))

@app.get("/projects/{p}")
def detail(p:str,owner:str=Depends(auth)):
    with store.tx() as db: return store.unpack(row(db,p,owner))

@app.get("/projects")
def projects(owner:str=Depends(auth)):
    with store.tx() as db:
        return [store.unpack(dict(x)) for x in db.execute("SELECT * FROM projects WHERE owner=? ORDER BY id DESC LIMIT 50",(owner,))]

@app.post("/projects/{p}/plan")
def plan(p:str,owner:str=Depends(auth)):
    with store.tx() as db:
        r=row(db,p,owner); data=json.loads(r["payload"]); rev=r["revision"]
        if r["state"]!="draft": raise HTTPException(409,"Project is not a draft")
        store.save(db,r,data,"planning")
    try:
        result=checkpoint_plan(data["brief"],data.get("memory",{}),p+":"+str(rev)+":"+uuid.uuid4().hex)
        if result["status"]=="review_required": prepare_review(p,rev,result["plan"])
    except Exception:
        with store.tx() as db:
            r=row(db,p,owner)
            if r["revision"]==rev and r["state"]=="planning": store.save(db,r,data,"draft")
        raise HTTPException(502,"Planning failed; retry from draft")
    data.update({k:result[k] for k in ("plan","craft","assessments","issues","trace","evidence","repair")})
    with store.tx() as db:
        r=row(db,p,owner)
        if r["revision"]!=rev or r["state"]!="planning": raise HTTPException(409,"Stale planning attempt")
        store.save(db,r,data,result["status"])
        return store.unpack(row(db,p,owner))

@app.post("/projects/{p}/review")
def review(p:str,body:Review,owner:str=Depends(auth)):
    with store.tx() as db:
        r=row(db,p,owner); data=json.loads(r["payload"])
        if r["revision"]!=body.revision or r["state"]!="review_required": raise HTTPException(409,"Stale or invalid review")
        if body.approve and not (body.rights_confirmed and data["brief"]["rights_attested"]): raise HTTPException(400,"Rights confirmation required")
        try: checkpoint_review(p,r["revision"],data["plan"],body.model_dump())
        except ValueError: raise HTTPException(409,"Conflicting review checkpoint")
        store.save(db,r,data,"approved" if body.approve else "rejected")
        return store.unpack(row(db,p,owner))

@app.post("/projects/{p}/choice")
def choice(p:str,body:Choice,owner:str=Depends(auth)):
    with store.tx() as db:
        r=row(db,p,owner); data=json.loads(r["payload"])
        if r["revision"]!=body.revision or r["state"] not in ("approved","rendered") or data["brief"]["mode"]!="interactive": raise HTTPException(409,"Choice unavailable")
        choices=data["plan"]["choices"]
        if body.index>=len(choices): raise HTTPException(400,"Unknown choice")
        next_data={"brief":data["brief"],"memory":{**data.get("memory",{}),"world_bible":data["plan"]["world_bible"],"choice":choices[body.index],"parent_revision":r["revision"],"previous_logline":data["plan"]["logline"],"previous_assessments":data.get("assessments",[])}}
        store.save(db,r,next_data,"draft",r["revision"]+1)
        return store.unpack(row(db,p,owner))

@app.post("/projects/{p}/render",status_code=202)
def render(p:str,owner:str=Depends(auth)):
    with store.tx() as db:
        r=row(db,p,owner)
        if r["state"] not in ("approved","queued","rendered"): raise HTTPException(409,"Approved plan required")
        existing=db.execute("SELECT * FROM jobs WHERE project=? AND revision=?",(p,r["revision"])).fetchone()
        if existing: return dict(existing)
        import time
        j=uuid.uuid4().hex
        db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,NULL)",(j,p,r["revision"],"queued",time.time()))
        store.save(db,r,json.loads(r["payload"]),"queued")
        return {"id":j,"state":"queued"}

@app.get("/projects/{p}/media")
def media(p:str,owner:str=Depends(auth)):
    with store.tx() as db:
        r=row(db,p,owner)
        if r["state"]!="rendered": raise HTTPException(404,"No current render")
        path=store.ROOT/(p+"-"+str(r["revision"])+".mp4")
        if not path.is_file(): raise HTTPException(404,"Artifact missing")
    return FileResponse(path,media_type="video/mp4",filename="cineverse-storyboard.mp4")

@app.get("/catalog")
def catalog(q:str="",owner:str=Depends(auth)):
    return retrieve(q[:500],[])

from .media_api import router as media_router
from .ops import install_metrics
app.include_router(media_router)
# Media router uses the same identity verifier via dependency override.
from .media_api import identity
app.dependency_overrides[identity]=auth
install_metrics(app)

from .telemetry import install as install_tracing
install_tracing(app)
