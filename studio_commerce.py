"""Private studio acquisition and contract accounting; no Netflix API or payment execution."""
import argparse
import json
import re
import sys
import sqlite3
from datetime import date
from pathlib import Path
from commerce import Commerce, require, identifier, sha, digest, file_hash, words

USES={"film","interactive","sequel","spinoff","promotion"}
KINDS={"performer","writer","director","studio","franchise","music","asset"}
ROLES={"performer","writer","director","studio","franchise","music","asset"}
def codes(values, pattern):
    require(isinstance(values,list) and 0<len(values)<=250 and all(isinstance(v,str) and re.fullmatch(pattern,v) for v in values) and len(set(values))==len(values),"Invalid scope codes")
    return set(values)

class Studio(Commerce):
    def property(self,d):
        identifier(d["id"])
        require(d["kind"] in KINDS,"Unknown property kind")
        require(isinstance(d["title"],str) and 0<len(d["title"])<=200,"Invalid title")
        require(d.get("reviewed") is True,"Operator must review ownership")
        sha(d["evidence"])
        words(d["notes"])
        with self.tx() as c:
            for parent in d.get("parents",[]): self._get(c,"property",parent)
            return self._put(c,"property",d["id"],d)

    def contract(self,d):
        for k in ("id","property","creator","payee","reviewer"): identifier(d[k])
        require(d["creator"]!=d["reviewer"] and d.get("signed_contract_reviewed") is True,"Independent contract review required")
        sha(d["evidence"])
        words(d["notes"])
        require(date.fromisoformat(d["start"])<=date.fromisoformat(d["end"]),"Invalid contract term")
        codes(d["territories"],r"[A-Z]{2}")
        codes(d["languages"],r"[a-z]{2,3}(?:-[A-Z]{2})?")
        require(isinstance(d["uses"],list) and d["uses"] and set(d["uses"])<=USES,"Invalid use rights")
        require(d.get("synthetic_media") is True,"AI production rights required")
        require(type(d["bps"]) is int and 0<=d["bps"]<=10000,"Invalid compensation rate")
        require(d["role"] in ROLES,"Invalid talent role")
        with self.tx() as c:
            p=self._get(c,"property",d["property"])
            require(p["kind"]==d["role"],"Property role mismatch")
            return self._put(c,"contract",d["id"],d)

    def withdraw(self,d):
        words(d["reason"])
        with self.tx() as c:
            self._get(c,"contract",d["id"])
            return self._put(c,"withdrawal",d["id"],d)

    def _scope(self,c,d):
        now=date.today().isoformat()
        require(d["use"] in USES,"Invalid distribution use")
        territories=codes(d["territories"],r"[A-Z]{2}")
        languages=codes(d["languages"],r"[a-z]{2,3}(?:-[A-Z]{2})?")
        start,end=date.fromisoformat(d["window_start"]),date.fromisoformat(d["window_end"])
        require(start<=end and end>=date.today(),"Invalid or expired distribution window")
        seen=set()
        shares={}
        require(isinstance(d["rights"],list) and 1<=len(d["rights"])<=100,"Declare all rights and contributors")
        for ref in d["rights"]:
            p=self._get(c,"property",ref["property"])
            g=self._get(c,"contract",ref["contract"])
            require(p["id"] not in seen,"Duplicate property")
            seen.add(p["id"])
            require(not self._exists(c,"withdrawal",g["id"]),"Contract withdrawn")
            require(g["property"]==p["id"] and g["creator"]==d["creator"] and d["use"] in g["uses"],"Contract scope mismatch")
            require(territories<=set(g["territories"]) and languages<=set(g["languages"]),"Territory or language not licensed")
            require(g["start"]<=min(now,d["window_start"]) and max(now,d["window_end"])<=g["end"],"Contract does not cover present and full window")
            key=g["role"]+":"+g["payee"]
            shares[key]=shares.get(key,0)+g["bps"]
        for ref in d["rights"]:
            p=self._get(c,"property",ref["property"])
            require(set(p.get("parents",[]))<=seen,"Missing parent franchise or underlying IP rights")
        require(sum(shares.values())<=10000,"Overallocated contract shares")
        return shares

    def _branches(self,d):
        branches=d.get("branches",[])
        if d["use"]!="interactive":
            require(not branches,"Interactive graph only for interactive licence")
            return
        require(isinstance(branches,list) and 1<=len(branches)<=100,"Interactive scene graph required")
        ids={identifier(b["id"]) for b in branches}
        require(len(ids)==len(branches) and d["entry"] in ids,"Duplicate scene or invalid entry")
        edges={b["id"]:b["next"] for b in branches}
        for b in branches:
            require(isinstance(b["next"],list) and len(b["next"])<=8 and set(b["next"])<=ids,"Invalid choice")
            sha(b["asset_hash"])
        visited=set()
        active=set()
        def walk(n):
            require(n not in active,"Interactive graph must be acyclic")
            if n in visited:return
            active.add(n)
            for m in edges[n]:walk(m)
            active.remove(n)
            visited.add(n)
        walk(d["entry"])
        require(visited==ids,"Unreachable scene")
        require(set(b["asset_hash"] for b in branches)<=set(a["output_hash"] for a in d["provenance"]),"Untracked branch media")

    def submit(self,d,video):
        for k in ("id","creator","project","reviewer"): identifier(d[k])
        require(d["creator"]!=d["reviewer"],"Independent studio reviewer required")
        require(type(d["revision"]) is int and d["revision"]>0,"Revision required")
        for k in ("all_rights_declared","originality_reviewed","performer_consent_reviewed","no_deceptive_endorsement","final_cut_reviewed","provenance_reviewed"):
            require(d.get(k) is True,"Missing "+k)
        words(d["originality_notes"])
        words(d["review_notes"])
        require(type(d["synthetic"]) is bool,"Synthetic media declaration required")
        require(isinstance(d["title"],str) and 0<len(d["title"])<=200,"Invalid title")
        require(Path(video).is_file() and Path(video).suffix.lower()==".mp4","Final MP4 required")
        require(isinstance(d["provenance"],list) and 1<=len(d["provenance"])<=500,"Scene provenance required")
        seen=set()
        for a in d["provenance"]:
            identifier(a["scene"])
            sha(a["output_hash"])
            sha(a["source_manifest_hash"])
            require(isinstance(a["model"],str) and 0<len(a["model"])<=150,"Provider/model or human source required")
            require(a["output_hash"] not in seen,"Duplicate asset entry")
            seen.add(a["output_hash"])
        self._branches(d)
        m=dict(d,video_hash=file_hash(video),disclosure="AI-assisted cinematic production" if d["synthetic"] else "No synthetic media declared")
        with self.tx() as c:
            m["shares"]=self._scope(c,m)
            for old in self._all(c,"submission"):
                require(old["video_hash"]!=m["video_hash"] or old["project"]==m["project"],"Duplicate film submitted across projects")
            m["manifest_hash"]=digest(m)
            return self._put(c,"submission",m["id"],m)

    def submit_local(self,d):
        """Bind an acquisition candidate to the existing owner-scoped final review.
        Local artifacts only; remote object-store exports use separately reviewed submit.
        """
        from cineverse import store
        from cineverse.artifacts import resolve_media
        store.init()
        with store.tx() as db:
            row=store.get(db,identifier(d["project"]),identifier(d["creator"]))
            require(row["revision"]==d["revision"],"Stale studio revision")
            approved=db.execute("SELECT approved FROM final_reviews WHERE project=? AND revision=?",(d["project"],d["revision"])).fetchone()
            require(approved and approved["approved"]==1,"Existing final-film approval required")
            a=db.execute("SELECT artifact FROM media_jobs WHERE project=? AND revision=? AND kind='assemble' AND state='done'",(d["project"],d["revision"])).fetchone()
            require(a and a["artifact"],"Completed assembly required")
            video=resolve_media(a["artifact"])
            require(isinstance(video,Path) and video.is_file(),"Only local immutable assembly files supported")
            return self.submit(dict(d,source="existing_final_review",source_assembly=a["artifact"]),video)

    def _validate_submission(self,c,key,video):
        m=self._get(c,"submission",key)
        require(m["video_hash"]==file_hash(video),"Final cut changed")
        require(self._scope(c,m)==m["shares"],"Compensation terms changed")
        return m

    def acquisition(self,d,video):
        identifier(d["buyer"])
        sha(d["agreement_hash"])
        require(d.get("signed_acquisition_reviewed") is True,"Actual executed agreement required")
        require(d["buyer"] not in {d.get("creator"),d.get("reviewer")},"Distinct buyer required")
        with self.tx() as c:
            m=self._validate_submission(c,d["id"],video)
            require(d["buyer"]!=m["creator"] and d["manifest_hash"]==m["manifest_hash"],"Acquisition manifest mismatch")
            require(d["territories"]==m["territories"] and d["languages"]==m["languages"] and d["window_start"]==m["window_start"] and d["window_end"]==m["window_end"],"Acquisition scope differs")
            return self._put(c,"acquisition",d["id"],dict(d,status="operator_recorded_not_distributed"))

    def handoff_studio(self,key,video):
        with self.tx() as c:
            m=self._validate_submission(c,key,video)
            a=self._get(c,"acquisition",key)
            require(a["manifest_hash"]==m["manifest_hash"],"Acquisition mismatch")
            require(m["window_start"]<=date.today().isoformat()<=m["window_end"],"Outside distribution window")
            from compliance import require_commercial_gate
            require_commercial_gate(key,video,m["manifest_hash"],"studio",a["buyer"],m["creator"],m["synthetic"],territories=m["territories"],window=[m["window_start"],m["window_end"]])
            return {"type":"private_manual_studio_delivery","submission":m["id"],"manifest_hash":m["manifest_hash"],"video_hash":m["video_hash"],"buyer":a["buyer"],"territories":m["territories"],"languages":m["languages"],"window_start":m["window_start"],"window_end":m["window_end"],"disclosure":m["disclosure"],"provenance":m["provenance"],"branches":m.get("branches",[]),"status":"not_uploaded"}

    def studio_receipt(self,d):
        identifier(d["id"])
        sha(d["report_hash"])
        require(d.get("final_net_receipt_verified") is True,"Verified final receipt required")
        require(type(d["amount"]) is int and 0<=d["amount"]<=10**15,"Integer minor units required")
        require(isinstance(d["currency"],str) and re.fullmatch(r"[A-Z]{3}",d["currency"]),"Currency required")
        start,end=date.fromisoformat(d["start"]),date.fromisoformat(d["end"])
        require(start<=end<=date.today(),"Invalid receipt period")
        with self.tx() as c:
            m=self._get(c,"submission",d["submission"])
            a=self._get(c,"acquisition",d["submission"])
            require(a["buyer"]==d["buyer"],"Buyer mismatch")
            require(m["window_start"]<=d["start"]<=d["end"]<=m["window_end"],"Receipt outside licensed term")
            for old in self._all(c,"studio_receipt"):
                require(old["report_hash"]!=d["report_hash"],"Receipt report already used")
                require(old["submission"]!=d["submission"] or d["end"]<old["start"] or d["start"]>old["end"],"Overlapping receipt period")
            allocations=[{"role":k.split(":",1)[0],"payee":k.split(":",1)[1],"minor_units":d["amount"]*v//10000} for k,v in sorted(m["shares"].items())]
            allocations.append({"role":"creator","payee":m["creator"],"minor_units":d["amount"]-sum(x["minor_units"] for x in allocations)})
            return self._put(c,"studio_receipt",d["id"],dict(d,allocations=allocations,status="accounted_not_paid"))

    def studio_settlement(self,d):
        sha(d["evidence"])
        require(d.get("external_payment_verified") is True,"External payment verification required")
        with self.tx() as c:
            r=self._get(c,"studio_receipt",d["id"])
            require(d["allocations"]==r["allocations"] and d["currency"]==r["currency"],"Allocation mismatch")
            return self._put(c,"studio_settlement",d["id"],d)

    def rights_graph(self,query):
        tokens=set(re.findall(r"\w+",query.lower()))
        require(0<len(tokens)<=100,"Query required")
        with self.tx() as c:
            props=self._all(c,"property")
            byid={p["id"]:p for p in props}
            ranked=sorted(props,key=lambda p:(-len(tokens & set(re.findall(r"\w+",(p["title"]+" "+p["id"]+" "+p["kind"]).lower()))),p["id"]))
            seeds=[p["id"] for p in ranked if tokens & set(re.findall(r"\w+",(p["title"]+" "+p["id"]+" "+p["kind"]).lower()))][:10]
            nodes=set(seeds)
            for _ in range(2):
                nodes|={parent for n in list(nodes) for parent in byid[n].get("parents",[])}
            grants=[dict(id=g["id"],property=g["property"],uses=g["uses"],territories=g["territories"],languages=g["languages"],start=g["start"],end=g["end"],revoked=self._exists(c,"withdrawal",g["id"]),evidence=g["evidence"]) for g in self._all(c,"contract") if g["property"] in nodes]
            return {"retrieval":"lexical_two_hop_graph_not_llm","properties":[byid[n] for n in sorted(nodes)],"contracts":grants,"edges":[{"from":n,"to":p,"relation":"underlying_rights"} for n in sorted(nodes) for p in byid[n].get("parents",[]) if p in nodes]}

    def catalogue(self):
        with self.tx() as c:
            return [{"id":m["id"],"title":m["title"],"use":m["use"],"territories":m["territories"],"languages":m["languages"],"acquired":self._exists(c,"acquisition",m["id"])} for m in self._all(c,"submission")]

    def studio_dashboard(self):
        with self.tx() as c:
            totals={}
            for r in self._all(c,"studio_receipt"):
                m=self._get(c,"submission",r["submission"])
                state="externally_paid" if self._exists(c,"studio_settlement",r["id"]) else "accounted_not_paid"
                for a in r["allocations"]:
                    key=(m["project"],r["currency"],state,a["role"],a["payee"])
                    totals[key]=totals.get(key,0)+a["minor_units"]
            return [dict(project=k[0],currency=k[1],state=k[2],role=k[3],payee=k[4],minor_units=v) for k,v in sorted(totals.items())]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",required=True)
    p.add_argument("action",choices=["property","contract","withdraw","submit","submit-local","acquisition","handoff-studio","studio-receipt","studio-settlement","rights-graph","catalogue","studio-dashboard"])
    p.add_argument("--input")
    p.add_argument("--video")
    p.add_argument("--id")
    p.add_argument("--query")
    a=p.parse_args()
    s=Studio(a.db)
    try:
        fn=getattr(s,a.action.replace("-","_"))
        if a.action=="rights-graph": result=fn(a.query or "")
        elif a.action=="handoff-studio": result=fn(a.id,a.video)
        elif a.action in {"catalogue","studio-dashboard"}: result=fn()
        else:
            d=json.loads(Path(a.input).read_text())
            result=fn(d,a.video) if a.action in {"submit","acquisition"} else fn(d)
        print(json.dumps(result,indent=2))
    except (ValueError,KeyError,TypeError,sqlite3.IntegrityError) as e:
        print("Held: "+str(e),file=sys.stderr);sys.exit(2)

if __name__=="__main__":main()
