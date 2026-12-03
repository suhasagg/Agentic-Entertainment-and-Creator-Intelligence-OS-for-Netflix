"""Revision-scoped media requests, explicit spend opt-in and final human approval."""
import os,json,time,uuid
from typing import Literal
from pathlib import Path
from fastapi import APIRouter,Depends,HTTPException
from fastapi.responses import FileResponse,RedirectResponse
from pydantic import BaseModel,Field
from . import store
from .artifacts import resolve_media
router=APIRouter()

def identity(): raise HTTPException(401,"Authentication required")
def owned(db,p,owner):
    try: return store.get(db,p,owner)
    except KeyError: raise HTTPException(404,"Project not found")
class Request(BaseModel):
    revision:int=Field(ge=1)
    scene:int=Field(ge=0,le=7)
    kind:Literal["image","video","voice","music","i2v","vfx","assemble"]
    confirm_spend:bool=False
class Taste(BaseModel):
    genres:list[str]=Field(default_factory=list,max_length=10)
    era:str=Field(default="original",max_length=80)
class Final(BaseModel):
    revision:int=Field(ge=1)
    approve:bool
    rights_confirmed:bool

@router.put("/taste")
def update_taste(body:Taste,owner=Depends(identity)):
    with store.tx() as db:
        db.execute("INSERT INTO taste VALUES(?,?) ON CONFLICT(owner) DO UPDATE SET payload=excluded.payload",(owner,body.model_dump_json()))
    return body
@router.get("/taste")
def taste(owner=Depends(identity)):
    with store.tx() as db:
        r=db.execute("SELECT payload FROM taste WHERE owner=?",(owner,)).fetchone()
    return json.loads(r["payload"]) if r else {"genres":[],"era":"original"}

@router.post("/projects/{p}/assets",status_code=202)
def request_asset(p:str,body:Request,owner=Depends(identity)):
    with store.tx() as db:
        row=owned(db,p,owner); data=json.loads(row["payload"])
        if row["revision"]!=body.revision or row["state"] not in ("approved","rendered"):
            raise HTTPException(409,"Current approved plan required")
        if body.scene>=len(data["plan"]["scenes"]) or (body.kind=="assemble" and body.scene!=0): raise HTTPException(400,"Invalid scene")
        if body.kind!="assemble":
            if os.getenv("MEDIA_LIVE")!="1" or not body.confirm_spend: raise HTTPException(403,"Live provider disabled or spend not confirmed")
            from .media_provider import configured
            if not configured(body.kind): raise HTTPException(503,"Model not configured")
        old=db.execute("SELECT * FROM media_jobs WHERE project=? AND revision=? AND scene=? AND kind=?",(p,body.revision,body.scene,body.kind)).fetchone()
        if old: return dict(old)
        if body.kind in ("i2v","vfx"):
            source="image" if body.kind=="i2v" else "video"
            src=db.execute("SELECT * FROM media_jobs WHERE project=? AND revision=? AND scene=? AND kind=? AND state='done'",(p,body.revision,body.scene,source)).fetchone()
            if not src: raise HTTPException(409,"Generate source asset first")
        if body.kind=="assemble":
            all_assets=list(db.execute("SELECT * FROM media_jobs WHERE project=? AND revision=?",(p,body.revision)))
            if any(a["state"] in ("queued","submitting","polling","polling_running","running","unknown") for a in all_assets): raise HTTPException(409,"Wait for active assets")
            for i in range(len(data["plan"]["scenes"])):
                if not any(a["scene"]==i and a["kind"] in ("image","video","i2v","vfx") and a["state"]=="done" for a in all_assets): raise HTTPException(409,"Every scene needs a completed visual asset")
        else:
            locked=db.execute("SELECT id FROM media_jobs WHERE project=? AND revision=? AND kind='assemble'",(p,body.revision)).fetchone()
            if locked: raise HTTPException(409,"Assembly already locked this revision")
        j=uuid.uuid4().hex
        db.execute("INSERT INTO media_jobs VALUES(?,?,?,?,?,'queued',NULL,NULL,NULL,?)",(j,p,body.revision,body.scene,body.kind,time.time()))
        store.audit(db,p,"asset:"+body.kind)
        return {"id":j,"state":"queued"}

@router.get("/projects/{p}/assets")
def assets(p:str,owner=Depends(identity)):
    with store.tx() as db:
        row=owned(db,p,owner)
        return [dict(x) for x in db.execute("SELECT id,scene,kind,state,error,artifact FROM media_jobs WHERE project=? AND revision=? ORDER BY scene,kind",(p,row["revision"]))]

@router.get("/projects/{p}/assets/{j}")
def asset(p:str,j:str,owner=Depends(identity)):
    with store.tx() as db:
        row=owned(db,p,owner)
        a=db.execute("SELECT * FROM media_jobs WHERE id=? AND project=? AND revision=? AND state='done'",(j,p,row["revision"])).fetchone()
        if not a: raise HTTPException(404,"Asset unavailable")
        name=a["artifact"]
    result=resolve_media(name)
    if isinstance(result,str): return RedirectResponse(result)
    if not result.is_file(): raise HTTPException(404,"Artifact missing")
    return FileResponse(result)

@router.post("/projects/{p}/final-review")
def final_review(p:str,body:Final,owner=Depends(identity)):
    with store.tx() as db:
        row=owned(db,p,owner)
        if row["revision"]!=body.revision or not db.execute("SELECT id FROM media_jobs WHERE project=? AND revision=? AND kind='assemble' AND state='done'",(p,body.revision)).fetchone(): raise HTTPException(409,"Completed assembly required")
        if body.approve and not body.rights_confirmed: raise HTTPException(400,"Confirm rights after viewing")
        db.execute("INSERT INTO final_reviews VALUES(?,?,?) ON CONFLICT(project,revision) DO UPDATE SET approved=excluded.approved",(p,body.revision,int(body.approve)))
        store.audit(db,p,"final-approved" if body.approve else "final-rejected")
    return {"approved":body.approve}

@router.get("/projects/{p}/handoff")
def handoff(p:str,owner=Depends(identity)):
    with store.tx() as db:
        row=owned(db,p,owner)
        if not db.execute("SELECT project FROM final_reviews WHERE project=? AND revision=? AND approved=1",(p,row["revision"])).fetchone(): raise HTTPException(409,"Final approval required")
        a=db.execute("SELECT id FROM media_jobs WHERE project=? AND revision=? AND kind='assemble' AND state='done'",(p,row["revision"])).fetchone()
        data=json.loads(row["payload"])
        return {"type":"manual-studio-handoff","project":p,"revision":row["revision"],"asset":"/projects/"+p+"/assets/"+a["id"],"plan":data["plan"],"disclosure":"AI-assisted; independent project; no Netflix publication"}
