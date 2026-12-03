"""Single-host transactional ledger. SQLite WAL; no multi-host claim."""
import json, os, sqlite3, uuid, time
from contextlib import contextmanager
from pathlib import Path

ROOT=Path(os.getenv("DATA_DIR","data"))
ROOT.mkdir(parents=True,exist_ok=True)
DB=ROOT/"cineverse.sqlite3"

@contextmanager
def tx():
    db=sqlite3.connect(DB,timeout=10)
    db.row_factory=sqlite3.Row
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except BaseException:
        db.rollback(); raise
    finally: db.close()

def init():
    with sqlite3.connect(DB) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript("""
        CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY, owner TEXT NOT NULL, idem TEXT NOT NULL, digest TEXT NOT NULL, revision INTEGER NOT NULL, state TEXT NOT NULL, payload TEXT NOT NULL, UNIQUE(owner,idem));
        CREATE TABLE IF NOT EXISTS history(project TEXT, revision INTEGER, payload TEXT, PRIMARY KEY(project,revision));
        CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, project TEXT NOT NULL, revision INTEGER NOT NULL, state TEXT NOT NULL, created REAL NOT NULL, error TEXT, UNIQUE(project,revision));
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, project TEXT, action TEXT, created REAL);
        """)

def audit(db,p,action):
    db.execute("INSERT INTO audit(project,action,created) VALUES(?,?,?)",(p,action,time.time()))

def get(db,p,owner):
    row=db.execute("SELECT * FROM projects WHERE id=? AND owner=?",(p,owner)).fetchone()
    if not row: raise KeyError(p)
    return dict(row)

def unpack(row):
    return {"id":row["id"],"revision":row["revision"],"state":row["state"],**json.loads(row["payload"])}

def save(db,row,payload,state,revision=None):
    rev=revision or row["revision"]
    encoded=json.dumps(payload)
    db.execute("UPDATE projects SET payload=?,state=?,revision=? WHERE id=?",(encoded,state,rev,row["id"]))
    db.execute("INSERT OR REPLACE INTO history VALUES(?,?,?)",(row["id"],rev,encoded))
    audit(db,row["id"],state)
