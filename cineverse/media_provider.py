"""Replicate version-pinned asynchronous adapter. Explicit per-model input contracts."""
import os,json,re
from urllib.parse import urlparse
import httpx

KINDS={"image","video","voice","music","i2v","vfx"}
def configured(kind):
    return kind in KINDS and bool(re.fullmatch("[a-f0-9]{64}",os.getenv("MEDIA_VERSION_"+kind.upper(),""))) and bool(os.getenv("REPLICATE_API_TOKEN"))

def client():
    return httpx.Client(base_url="https://api.replicate.com/v1",headers={"Authorization":"Bearer "+os.environ["REPLICATE_API_TOKEN"]},timeout=45,follow_redirects=False)

def submit(kind,prompt,source=None):
    if not configured(kind): raise ValueError("Provider disabled")
    fields=json.loads(os.getenv("MEDIA_INPUT_"+kind.upper(),"{}"))
    if not isinstance(fields,dict): raise ValueError("Input mapping must be object")
    field=os.getenv("MEDIA_PROMPT_FIELD_"+kind.upper(),"prompt")
    fields[field]=prompt
    if source:
        fields[os.getenv("MEDIA_SOURCE_FIELD_"+kind.upper(),"image" if kind=="i2v" else "video")]=source
    with client() as c:
        r=c.post("/predictions",json={"version":os.environ["MEDIA_VERSION_"+kind.upper()],"input":fields})
        r.raise_for_status()
        rid=r.json()["id"]
        if not re.fullmatch("[a-zA-Z0-9_-]{1,100}",rid): raise ValueError("Invalid provider ID")
        return rid

def poll(rid):
    if not re.fullmatch("[a-zA-Z0-9_-]{1,100}",rid): raise ValueError("Invalid provider ID")
    with client() as c:
        r=c.get("/predictions/"+rid);r.raise_for_status()
        return r.json()

def download(url,target):
    parsed=urlparse(url)
    if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.password or parsed.port not in (None,443) or not (parsed.hostname=="replicate.delivery" or parsed.hostname.endswith(".replicate.delivery")):
        raise ValueError("Untrusted output host")
    limit=int(os.getenv("MEDIA_MAX_BYTES","150000000"))
    with httpx.Client(timeout=60,follow_redirects=False) as c,c.stream("GET",url) as r:
        r.raise_for_status()
        count=0
        with open(target,"wb") as out:
            for chunk in r.iter_bytes():
                count+=len(chunk)
                if count>limit: raise ValueError("Asset exceeds limit")
                out.write(chunk)
