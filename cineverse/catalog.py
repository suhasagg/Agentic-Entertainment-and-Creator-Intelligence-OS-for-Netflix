"""Synthetic, original catalog. No scraping or Netflix private data."""
from collections import deque

NODES = {
    "aurora": {"kind":"title","name":"Aurora Station","genres":["science fiction","mystery"],"rights":"original-demo"},
    "echo": {"kind":"title","name":"Echo Harbor","genres":["mystery","drama"],"rights":"original-demo"},
    "neon": {"kind":"title","name":"Neon Transit","genres":["action","nostalgia"],"rights":"original-demo"},
    "mira": {"kind":"character","name":"Mira Vale"},
    "sol": {"kind":"character","name":"Sol Chen"},
    "orbital": {"kind":"universe","name":"Orbital Tales"},
    "harbor": {"kind":"location","name":"Echo Harbor"},
    "retro": {"kind":"era","name":"1990s-inspired"},
}
EDGES = [
    ("aurora","features","mira"),("echo","features","mira"),
    ("aurora","belongs_to","orbital"),("echo","belongs_to","orbital"),
    ("echo","set_in","harbor"),("neon","features","sol"),("neon","style","retro")
]

def retrieve(query: str, genres: list[str], hops: int=2) -> list[dict]:
    words=set(query.lower().split()) | {w for g in genres for w in g.lower().split()}
    seeds=[]
    for key,node in NODES.items():
        hay=(node["name"]+" "+" ".join(node.get("genres",[]))).lower().split()
        if words.intersection(hay): seeds.append(key)
    q=deque((k,[k],[]) for k in seeds)
    seen=set(); results=[]
    while q and len(results)<20:
        key,path,relations=q.popleft()
        if key in seen: continue
        seen.add(key)
        results.append({"id":key,"node":NODES[key],"path":path,"relations":relations})
        if len(relations)>=min(hops,3): continue
        for a,rel,b in EDGES:
            if a==key and b not in path: q.append((b,path+[b],relations+[rel]))
            if b==key and a not in path: q.append((a,path+[a],relations+["inverse:"+rel]))
    return results
