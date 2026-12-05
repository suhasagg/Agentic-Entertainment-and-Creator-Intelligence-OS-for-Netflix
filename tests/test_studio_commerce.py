import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from studio_commerce import Studio

class StudioTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.s=Studio(Path(tmp.name)/"studio.db")
        self.v=Path(tmp.name)/"movie.mp4"
        self.v.write_bytes(b"sample")
        self.s.property(dict(id="world",kind="franchise",title="Original world",evidence="a"*64,reviewed=True,notes="Reviewed synthetic fixture rights"))
        self.s.contract(dict(id="g",property="world",creator="creator",payee="owner",reviewer="reviewer",signed_contract_reviewed=True,evidence="b"*64,notes="Reviewed synthetic contract fixture",start="2020-01-01",end="2099-01-01",territories=["IN"],languages=["en"],uses=["film","interactive"],synthetic_media=True,bps=2500,role="franchise"))
        self.m=dict(id="submission",creator="creator",project="project",reviewer="reviewer",revision=1,title="Original film",all_rights_declared=True,originality_reviewed=True,performer_consent_reviewed=True,no_deceptive_endorsement=True,final_cut_reviewed=True,provenance_reviewed=True,originality_notes="Reviewed originality of sample film",review_notes="Reviewed entire sample media inventory",synthetic=True,use="film",territories=["IN"],languages=["en"],window_start="2020-01-01",window_end="2099-01-01",rights=[dict(property="world",contract="g")],provenance=[dict(scene="s1",output_hash="c"*64,source_manifest_hash="d"*64,model="test")])

    def test_acquisition_receipt_and_revocation(self):
        m=self.s.submit(self.m,self.v)
        self.s.acquisition(dict(id=m["id"],buyer="studio",agreement_hash="e"*64,signed_acquisition_reviewed=True,manifest_hash=m["manifest_hash"],territories=m["territories"],languages=m["languages"],window_start=m["window_start"],window_end=m["window_end"]),self.v)
        with patch("compliance.require_commercial_gate",return_value={"status":"operator_gate_pass_not_platform_approval"}):
            self.assertEqual(self.s.handoff_studio(m["id"],self.v)["status"],"not_uploaded")
        r=self.s.studio_receipt(dict(id="receipt",submission=m["id"],buyer="studio",report_hash="f"*64,final_net_receipt_verified=True,amount=1001,currency="USD",start="2020-01-01",end="2020-01-31"))
        self.assertEqual([250,751],[a["minor_units"] for a in r["allocations"]])
        self.s.studio_settlement(dict(id="receipt",currency="USD",allocations=r["allocations"],evidence="1"*64,external_payment_verified=True))
        self.assertTrue(all(x["state"]=="externally_paid" for x in self.s.studio_dashboard()))
        self.s.withdraw(dict(id="g",reason="Fixture grant revoked by its owner"))
        with self.assertRaises(ValueError): self.s.handoff_studio(m["id"],self.v)

    def test_scope_and_provenance(self):
        with self.assertRaises(ValueError): self.s.submit(dict(self.m,territories=["US"]),self.v)
        with self.assertRaises(ValueError): self.s.submit(dict(self.m,provenance=[]),self.v)
        self.assertTrue(self.s.rights_graph("world")["contracts"])

    def test_interactive(self):
        branches=[dict(id="a",next=["b"],asset_hash="c"*64),dict(id="b",next=[],asset_hash="c"*64)]
        m=dict(self.m,use="interactive",entry="a",branches=branches)
        self.s.submit(m,self.v)
        branches[1]["next"]=["a"]
        with self.assertRaises(ValueError): self.s.submit(dict(m,id="another"),self.v)
