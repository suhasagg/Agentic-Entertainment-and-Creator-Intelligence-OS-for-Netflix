import os
from cineverse.models import Brief
from cineverse.agents import build, ROLES
from cineverse.catalog import retrieve
from cineverse.provider import Model

def offline():
    os.environ.pop("MODEL_ENDPOINT",None)
    return build(Model())

def test_all_modes():
    graph=offline()
    for mode in ROLES:
        brief=Brief(mode=mode,prompt="science fiction mystery",genres=["science fiction"],duration=120,rights_attested=True)
        out=graph.invoke({"brief":brief.model_dump(mode="json"),"memory":{},"trace":[],"repair":0})
        assert out["status"]=="review_required",out["issues"]
        assert len(out["craft"])==5
        assert len(out["assessments"])==4
        assert sum(s["seconds"] for s in out["plan"]["scenes"])==120
        assert all(a["score"] is None for a in out["assessments"])

def test_rights():
    b=Brief(mode="studio",prompt="Original movie")
    result=offline().invoke({"brief":b.model_dump(mode="json"),"trace":[]})
    assert result["status"]=="rejected"

def test_graph_paths():
    rows=retrieve("Aurora",[])
    assert any(x["id"]=="echo" and len(x["path"])==3 for x in rows)
    assert all(len(x["relations"])==len(x["path"])-1 for x in rows)

def test_branch_memory():
    b=Brief(mode="interactive",prompt="Space adventure",rights_attested=True)
    result=offline().invoke({"brief":b.model_dump(mode="json"),"memory":{"choice":"Investigate signal","world_bible":"Persistent world"},"trace":[]})
    assert result["plan"]["world_bible"]=="Persistent world"
    assert "Investigate signal" in result["plan"]["scenes"][0]["action"]
