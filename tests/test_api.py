from fastapi.testclient import TestClient
from cineverse import store
from cineverse.api import app

def test_lifecycle_and_isolation(tmp_path,monkeypatch):
    monkeypatch.setattr(store,"ROOT",tmp_path)
    monkeypatch.setattr(store,"DB",tmp_path/"test.db")
    monkeypatch.setenv("CINEVERSE_TOKENS",'{"alice":"secret-a","bob":"secret-b"}')
    monkeypatch.delenv("MODEL_ENDPOINT",raising=False)
    store.init()
    client=TestClient(app)
    a={"Authorization":"Bearer secret-a","Idempotency-Key":"request-1"}
    b={"Authorization":"Bearer secret-b"}
    body={"mode":"interactive","prompt":"Original space adventure","rights_attested":True}
    r=client.post("/projects",json=body,headers=a); assert r.status_code==201,r.text
    p=r.json()["id"]; path="/projects/"+p
    assert client.post("/projects",json=body,headers=a).json()["id"]==p
    assert client.get(path,headers=b).status_code==404
    assert client.post(path+"/render",headers=a).status_code==409
    assert client.post(path+"/plan",headers=a).json()["state"]=="review_required"
    assert client.post(path+"/review",json={"revision":2,"rights_confirmed":True,"approve":True},headers=a).status_code==409
    assert client.post(path+"/review",json={"revision":1,"rights_confirmed":True,"approve":True},headers=a).json()["state"]=="approved"
    assert client.post(path+"/choice",json={"revision":1,"index":0},headers=a).json()["revision"]==2
    assert client.get(path,headers=a).json()["state"]=="draft"
    assert client.get(path+"/media",headers=a).status_code==404
