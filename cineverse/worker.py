"""Durable local storyboard jobs, not photorealistic generated films."""
import json, subprocess, tempfile, time
from pathlib import Path
from . import store

def render_plan(plan, output, portrait=False):
    w,h=(720,1280) if portrait else (1280,720)
    with tempfile.TemporaryDirectory(dir=store.ROOT) as d:
        d=Path(d); clips=[]
        for i,scene in enumerate(plan["scenes"]):
            title=d/f"title{i}.txt"; title.write_text(scene["title"]+"\n"+scene["action"],encoding="utf8")
            clip=d/f"{i}.mp4"
            # Use a relative textfile and disable expansion of user-controlled text.
            filter=f"drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:textfile={title.name}:expansion=none:fontcolor=white:fontsize=24:x=40:y=(h-text_h)/2"
            subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","lavfi","-i",f"color=c=0x181820:s={w}x{h}:r=24","-vf",filter,"-t",str(scene["seconds"]),"-c:v","libx264","-pix_fmt","yuv420p",clip.name],cwd=d,check=True,timeout=90)
            clips.append(clip)
        manifest=d/"concat.txt"; manifest.write_text("".join("file '"+c.name+"'\n" for c in clips))
        tmp=d/"final.mp4"
        subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","1","-i",manifest.name,"-c","copy",tmp.name],cwd=d,check=True,timeout=60)
        tmp.replace(output.resolve())

def run_one(job_id=None):
    with store.tx() as db:
        j=(db.execute("SELECT * FROM jobs WHERE id=? AND state='queued'",(job_id,)) if job_id else db.execute("SELECT * FROM jobs WHERE state='queued' ORDER BY created LIMIT 1")).fetchone()
        if not j: return False
        j=dict(j)
        r=db.execute("SELECT * FROM projects WHERE id=?",(j["project"],)).fetchone()
        if not r or r["revision"]!=j["revision"] or r["state"]!="queued":
            db.execute("UPDATE jobs SET state='cancelled' WHERE id=?",(j["id"],)); return True
        r=dict(r); data=json.loads(r["payload"])
        db.execute("UPDATE jobs SET state='running' WHERE id=?",(j["id"],))
    output=store.ROOT/(j["project"]+"-"+str(j["revision"])+".mp4")
    try:
        render_plan(data["plan"],output,data["brief"]["mode"]=="shorts")
    except Exception:
        with store.tx() as db:
            db.execute("UPDATE jobs SET state='failed',error='render failed' WHERE id=?",(j["id"],))
            store.save(db,r,data,"render_failed")
        return True
    with store.tx() as db:
        current=db.execute("SELECT * FROM projects WHERE id=?",(j["project"],)).fetchone()
        if current["revision"]==j["revision"] and current["state"]=="queued":
            db.execute("UPDATE jobs SET state='done' WHERE id=?",(j["id"],))
            store.save(db,dict(current),data,"rendered")
        else:
            db.execute("UPDATE jobs SET state='cancelled' WHERE id=?",(j["id"],))
    return True

if __name__=="__main__":
    store.init()
    while True:
        if not run_one(): time.sleep(1)
