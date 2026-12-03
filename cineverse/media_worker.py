"""Durable provider intent; ambiguous submissions are never retried automatically."""
import os,json,time,tempfile,base64
from pathlib import Path
from . import store,media_provider,artifacts,assembly

def change(j,state,remote=None,artifact=None,error=None):
    with store.tx() as db:
        db.execute("UPDATE media_jobs SET state=?,remote=COALESCE(?,remote),artifact=COALESCE(?,artifact),error=? WHERE id=?",(state,remote,artifact,error,j["id"]))

def one(job_id=None):
    with store.tx() as db:
        # Polling is claimed exclusively; operator can recover polling_running with known remote ID.
        r=(db.execute("SELECT * FROM media_jobs WHERE id=? AND state IN ('queued','polling')",(job_id,)) if job_id else db.execute("SELECT * FROM media_jobs WHERE state IN ('queued','polling') ORDER BY CASE WHEN state='queued' THEN 0 ELSE 1 END,created LIMIT 1")).fetchone()
        if not r: return False
        j=dict(r)
        p=db.execute("SELECT * FROM projects WHERE id=?",(j["project"],)).fetchone()
        if not p or p["revision"]!=j["revision"] or p["state"] not in ("approved","rendered","queued"):
            db.execute("UPDATE media_jobs SET state='cancelled' WHERE id=?",(j["id"],));return True
        data=json.loads(p["payload"])
        assets=[dict(a) for a in db.execute("SELECT * FROM media_jobs WHERE project=? AND revision=? AND state='done'",(j["project"],j["revision"]))]
        state="polling_running" if j["state"]=="polling" else "running" if j["kind"]=="assemble" else "submitting"
        db.execute("UPDATE media_jobs SET state=? WHERE id=?",(state,j["id"]))
    try:
        with tempfile.TemporaryDirectory(dir=store.ROOT) as tmp:
            work=Path(tmp).resolve()
            kind=j["kind"]
            ext="png" if kind=="image" else "mp3" if kind in ("voice","music") else "mp4"
            dest=work/(j["id"]+"."+ext)
            if kind=="assemble":
                assembly.assemble(data["plan"],assets,data["brief"]["mode"]=="shorts",work,dest)
            elif state=="submitting":
                if os.getenv("MEDIA_LIVE")!="1":
                    change(j,"failed",error="Live generation disabled");return True
                scene=data["plan"]["scenes"][j["scene"]]
                prompt="Original fictional content. World and character continuity: "+data["plan"]["world_bible"]+"; scene: "+scene["action"]+"; camera: "+scene["camera"]+"; audio: "+scene["audio"]
                source=None
                if kind in ("i2v","vfx"):
                    src=next(a for a in assets if a["scene"]==j["scene"] and a["kind"]==("image" if kind=="i2v" else "video"))
                    path=work/src["artifact"];artifacts.materialize(src["artifact"],path)
                    if path.stat().st_size>10_000_000: raise ValueError("Input too large")
                    source="data:"+("image/png" if kind=="i2v" else "video/mp4")+";base64,"+base64.b64encode(path.read_bytes()).decode()
                remote=media_provider.submit(kind,prompt,source);change(j,"polling",remote=remote);return True
            else:
                status=media_provider.poll(j["remote"])
                if status["status"] in ("starting","processing"):
                    change(j,"polling");time.sleep(2);return True
                if status["status"]!="succeeded":
                    change(j,"failed",error="Provider terminal failure");return True
                url=status["output"]
                if isinstance(url,list): url=url[0]
                if not isinstance(url,str): raise ValueError("Unexpected model output contract")
                raw=work/"input";media_provider.download(url,raw)
                assembly.normalize(kind,raw,dest,work)
            final=store.ROOT/dest.name
            dest.replace(final.resolve())
            name=artifacts.publish(final)
            change(j,"done",artifact=name)
            if os.getenv("S3_BUCKET"): final.unlink(missing_ok=True)
    except Exception as exc:
        import httpx, logging
        logging.getLogger(__name__).warning("Media job %s failed in %s (%s)",j["id"],state,type(exc).__name__)
        recoverable=state=="polling_running" and bool(j.get("remote")) and isinstance(exc,httpx.RequestError)
        change(j,"unknown" if state=="submitting" else "polling" if recoverable else "failed",error="Provider/assembly operation failed; inspect operator logs before retry")
        if recoverable: time.sleep(3)
    return True

if __name__=="__main__":
    store.init()
    while True:
        if not one(): time.sleep(1)
