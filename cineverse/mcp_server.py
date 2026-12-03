"""Read-only local stdio MCP tools. Dedicated operator token, no spending/publish tools."""
import os
import httpx
from mcp.server.fastmcp import FastMCP
mcp=FastMCP("Cineverse cinema intelligence")
def get(path,params=None):
    with httpx.Client(base_url=os.getenv("CINEVERSE_API","http://127.0.0.1:8000"),headers={"Authorization":"Bearer "+os.environ["CINEVERSE_MCP_TOKEN"]},timeout=20,follow_redirects=False) as c:
        r=c.get(path,params=params);r.raise_for_status();return r.json()
def pid(p):
    import re
    if not re.fullmatch("[a-f0-9]{32}",p): raise ValueError("Invalid project ID")
    return p
@mcp.tool()
def catalog_discovery(query:str)->list:
    """Retrieve original demonstration catalog graph evidence."""
    return get("/catalog",{"q":query[:500]})
@mcp.tool()
def project_summary(project_id:str)->dict:
    """Read only the configured token owner's project, without access to other owners."""
    p=get("/projects/"+pid(project_id))
    return {k:p[k] for k in ("id","state","revision","plan","issues","assessments") if k in p}
@mcp.tool()
def asset_status(project_id:str)->list:
    """Read current revision asset job statuses; cannot submit generation."""
    return get("/projects/"+pid(project_id)+"/assets")
if __name__=="__main__": mcp.run(transport="stdio")
