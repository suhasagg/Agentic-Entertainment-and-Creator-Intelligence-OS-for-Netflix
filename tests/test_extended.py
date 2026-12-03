import os,subprocess,shutil
from pathlib import Path
from fastapi.testclient import TestClient
from cineverse import store
from cineverse.api import app
from cineverse.media_provider import configured,download
from cineverse.artifacts import validate
import pytest

def test_media_rights_and_taste(tmp_path,monkeypatch):
    monkeypatch.delenv("DATABASE_URL",raising=False)
    monkeypatch.delenv("MODEL_ENDPOINT",raising=False)
    monkeypatch.delenv("REDIS_URL",raising=False)
    monkeypatch.setenv("MEDIA_LIVE","0")
    monkeypatch.setattr(store,"ROOT",tmp_path)
    monkeypatch.setattr(store,"DB",tmp_path/"test.sqlite")
    monkeypatch.setenv("CINEVERSE_TOKENS",'{"alice":"a","bob":"b"}')
    store.init()
    c=TestClient(app);a={"Authorization":"Bearer a","Idempotency-Key":"test-key-123"};b={"Authorization":"Bearer b"}
    assert c.put("/taste",headers=a,json={"genres":["mystery"],"era":"1990s"}).status_code==200
    assert c.get("/taste",headers=b).json()["genres"]==[]
    p=c.post("/projects",headers=a,json={"mode":"studio","prompt":"Original space cinema","rights_attested":True}).json()
    path="/projects/"+p["id"]
    assert p["memory"]["taste"]["genres"]==["mystery"]
    req={"revision":1,"scene":0,"kind":"video","confirm_spend":True}
    assert c.post(path+"/assets",headers=a,json=req).status_code==409
    assert c.get(path+"/assets",headers=b).status_code==404
    result=c.post(path+"/plan",headers=a);assert result.status_code==200,result.text
    assert c.post(path+"/review",headers=a,json={"revision":1,"approve":True,"rights_confirmed":True}).status_code==200
    assert c.post(path+"/assets",headers=a,json=req).status_code==403
    assert c.post(path+"/assets",headers=a,json={**req,"kind":"assemble"}).status_code==409
    assert c.get(path+"/handoff",headers=a).status_code==409
    assert (tmp_path/"graph-checkpoints.sqlite3").exists()

def test_provider_and_storage_boundaries(monkeypatch,tmp_path):
    monkeypatch.setenv("MEDIA_VERSION_IMAGE","unpinned")
    assert not configured("image")
    with pytest.raises(ValueError): download("https://example.org/evil",tmp_path/"bad")
    with pytest.raises(ValueError): validate("../private.mp4")

@pytest.mark.skipif(shutil.which("ffmpeg") is None,reason="FFmpeg not installed")
def test_real_storyboard(tmp_path,monkeypatch):
    from cineverse.worker import render_plan
    monkeypatch.setattr(store,"ROOT",tmp_path)
    target=tmp_path/"story.mp4"
    render_plan({"scenes":[{"title":"One","action":"First scene","seconds":2},{"title":"Two","action":"Second scene","seconds":2}]},target)
    assert target.stat().st_size>1000

@pytest.mark.skipif(shutil.which("ffmpeg") is None,reason="FFmpeg not installed")
def test_real_assembly(tmp_path,monkeypatch):
    from cineverse.assembly import assemble
    monkeypatch.setattr(store,"ROOT",tmp_path)
    monkeypatch.delenv("S3_BUCKET",raising=False)
    name="a"*32+".png"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-f","lavfi","-i","color=red:s=320x180","-frames:v","1","-threads","1",str(tmp_path/name)],check=True)
    work=tmp_path/"work";work.mkdir()
    assets=[{"scene":i,"kind":"image","state":"done","artifact":name} for i in range(2)]
    target=work/"out.mp4"
    assemble({"scenes":[{"seconds":2},{"seconds":2}]},assets,False,work,target)
    assert target.stat().st_size>1000
