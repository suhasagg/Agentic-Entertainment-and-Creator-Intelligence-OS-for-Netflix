"""Optional shared rate limits and low-cardinality process metrics."""
import os,time
from fastapi import HTTPException

def quota(owner):
    if not os.getenv("REDIS_URL"): return
    import redis,hashlib
    key="cineverse:quota:"+hashlib.sha256(owner.encode()).hexdigest()+":"+str(int(time.time())//60)
    try:
        client=redis.Redis.from_url(os.environ["REDIS_URL"],socket_timeout=2)
        with client.pipeline(transaction=True) as p:
            p.incr(key);p.expire(key,120);count,_=p.execute()
    except Exception: raise HTTPException(503,"Quota store unavailable")
    if count>int(os.getenv("REQUESTS_PER_MINUTE","60")): raise HTTPException(429,"Request quota exceeded")

def install_metrics(app):
    from prometheus_client import Counter,Histogram,generate_latest,CONTENT_TYPE_LATEST
    from fastapi.responses import Response
    requests=Counter("cineverse_requests_total","HTTP requests",["method","status"])
    latency=Histogram("cineverse_request_seconds","HTTP latency",["method"])
    @app.middleware("http")
    async def measure(request,call_next):
        start=time.monotonic()
        try:
            response=await call_next(request)
            requests.labels(request.method,str(response.status_code)).inc()
            return response
        finally: latency.labels(request.method).observe(time.monotonic()-start)
    @app.get("/metrics",include_in_schema=False)
    def metrics(): return Response(generate_latest(),media_type=CONTENT_TYPE_LATEST)
