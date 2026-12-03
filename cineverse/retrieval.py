"""Optional Neo4j graph and Qdrant semantic seed retrieval; local catalog fallback only when not configured."""
import os, re
from contextlib import closing
from .catalog import retrieve as local_retrieve, NODES, EDGES

def embedding(text):
    import httpx
    endpoint=os.environ["EMBEDDING_ENDPOINT"]
    if not endpoint.startswith("https://"): raise ValueError("Embedding endpoint must use HTTPS")
    with httpx.Client(timeout=30,follow_redirects=False) as c:
        r=c.post(endpoint,headers={"Authorization":"Bearer "+os.environ["EMBEDDING_API_KEY"]},json={"model":os.environ["EMBEDDING_MODEL"],"input":text[:4000]})
        r.raise_for_status()
        return r.json()["data"][0]["embedding"]

def neo4j_driver():
    from neo4j import GraphDatabase
    return GraphDatabase.driver(os.environ["NEO4J_URI"],auth=(os.environ["NEO4J_USER"],os.environ["NEO4J_PASSWORD"]))

def qdrant():
    from qdrant_client import QdrantClient
    return QdrantClient(url=os.environ["QDRANT_URL"],api_key=os.getenv("QDRANT_API_KEY"),timeout=15)

def retrieve(query,genres,hops=2):
    if not os.getenv("NEO4J_URI"): return local_retrieve(query,genres,hops)
    tokens=list(set(re.findall(r"[\w-]+",(query+" "+" ".join(genres)).lower())))[:40]
    seeds=[]
    if os.getenv("QDRANT_URL"):
        with closing(qdrant()) as q:
            points=q.query_points(collection_name="cineverse_original",query=embedding(query+" "+" ".join(genres)),limit=8,with_payload=True).points
            seeds=[p.payload["catalog_id"] for p in points if p.payload and p.payload.get("catalog_id") in NODES]
    with neo4j_driver() as driver:
        records,_,_=driver.execute_query("""
            MATCH (s:CineverseNode)
            WHERE s.rights = 'original-demo' AND (s.id IN $seeds OR any(w IN $tokens WHERE w IN split(toLower(s.name+' '+s.genre_text),' ')))
            WITH s ORDER BY CASE WHEN s.id IN $seeds THEN 0 ELSE 1 END, s.id LIMIT 8
            MATCH p=(s)-[:CINEVERSE_REL*0..2]-(n:CineverseNode)
            WHERE all(x IN nodes(p) WHERE x.rights = 'original-demo') AND length(p) <= $hops
            RETURN n.id AS id, n.name AS name, n.kind AS kind, [x IN nodes(p)|x.id] AS path,
                   [x IN relationships(p)|x.kind] AS relations
            ORDER BY length(p), n.id LIMIT 100
        """,seeds=seeds,tokens=tokens,hops=max(0,min(2,hops)),database_=os.getenv("NEO4J_DATABASE","neo4j"))
    result={}
    for row in records:
        if row["id"] in NODES:
            result.setdefault(row["id"],{"id":row["id"],"node":NODES[row["id"]],"path":row["path"],"relations":row["relations"]})
    return list(result.values())[:20]

def seed():
    import uuid
    with neo4j_driver() as d:
        for key,node in NODES.items():
            d.execute_query("MERGE (n:CineverseNode {id:$id}) SET n.name=$name,n.kind=$kind,n.genre_text=$genres,n.rights='original-demo'",id=key,name=node["name"],kind=node["kind"],genres=" ".join(node.get("genres",[])),database_=os.getenv("NEO4J_DATABASE","neo4j"))
        for a,r,b in EDGES:
            d.execute_query("MATCH (a:CineverseNode {id:$a}),(b:CineverseNode {id:$b}) MERGE (a)-[:CINEVERSE_REL {kind:$r}]->(b)",a=a,b=b,r=r,database_=os.getenv("NEO4J_DATABASE","neo4j"))
    if os.getenv("QDRANT_URL"):
        from qdrant_client.models import VectorParams, Distance, PointStruct
        with closing(qdrant()) as q:
            points=[PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL,"cineverse:"+k)),vector=embedding(n["name"]+" "+" ".join(n.get("genres",[]))),payload={"catalog_id":k}) for k,n in NODES.items()]
            if not q.collection_exists("cineverse_original"):
                q.create_collection("cineverse_original",vectors_config=VectorParams(size=len(points[0].vector),distance=Distance.COSINE))
            q.upsert("cineverse_original",points=points,wait=True)

if __name__=="__main__": seed()
