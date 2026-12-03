import pytest
from cineverse import store
from cineverse.review_graph import prepare,decide,digest,graph,config
from cineverse.checkpoints import checkpoint

def test_persisted_review_interrupt(tmp_path,monkeypatch):
    monkeypatch.setattr(store,"ROOT",tmp_path)
    monkeypatch.delenv("DATABASE_URL",raising=False)
    p="a"*32;plan={"title":"Original scene"}
    d=prepare(p,1,plan)
    with checkpoint() as cp:
        snap=graph(cp).get_state(config(p,1,d))
        assert snap.next
        assert not snap.values.get("decision")
    decision={"revision":1,"rights_confirmed":True,"approve":True}
    assert decide(p,1,plan,decision)==decision
    assert decide(p,1,plan,decision)==decision
    with pytest.raises(ValueError): decide(p,1,plan,{**decision,"approve":False})
