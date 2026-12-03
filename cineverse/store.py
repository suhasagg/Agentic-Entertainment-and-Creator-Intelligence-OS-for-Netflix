"""SQLite local ledger or PostgreSQL with serialized write transactions."""
import json, os, sqlite3, uuid, time
from contextlib import contextmanager
from pathlib import Path

ROOT=Path(os.getenv("DATA_DIR","data"))
ROOT.mkdir(parents=True,exist_ok=True)
DB=ROOT/"cineverse.sqlite3"

class Postgres:
    def __init__(self,conn): self.conn=conn
    def execute(self,sql,args=()): return self.conn.execute(sql.replace("?","%s"),args)

@contextmanager
def tx():
    if os.getenv("DATABASE_URL"):
        import psycopg
        from psycopg.rows import dict_row
        with psycopg.connect(os.environ["DATABASE_URL"],row_factory=dict_row) as conn:
            conn.execute("SELECT pg_advisory_xact_lock(73190322)")
            yield Postgres(conn)
        return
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
    ddl="""
        CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY, owner TEXT NOT NULL, idem TEXT NOT NULL, digest TEXT NOT NULL, revision INTEGER NOT NULL, state TEXT NOT NULL, payload TEXT NOT NULL, UNIQUE(owner,idem));
        CREATE TABLE IF NOT EXISTS history(project TEXT, revision INTEGER, payload TEXT, PRIMARY KEY(project,revision));
        CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, project TEXT NOT NULL, revision INTEGER NOT NULL, state TEXT NOT NULL, created DOUBLE PRECISION NOT NULL, error TEXT, UNIQUE(project,revision));
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, project TEXT, action TEXT, created DOUBLE PRECISION);
        CREATE TABLE IF NOT EXISTS media_jobs(id TEXT PRIMARY KEY, project TEXT NOT NULL, revision INTEGER NOT NULL, scene INTEGER NOT NULL, kind TEXT NOT NULL, state TEXT NOT NULL, remote TEXT, artifact TEXT, error TEXT, created DOUBLE PRECISION NOT NULL, UNIQUE(project,revision,scene,kind));
        CREATE TABLE IF NOT EXISTS taste(owner TEXT PRIMARY KEY, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS final_reviews(project TEXT, revision INTEGER, approved INTEGER NOT NULL, PRIMARY KEY(project,revision));
        CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, project TEXT NOT NULL, event TEXT NOT NULL, sent INTEGER NOT NULL DEFAULT 0);
        """
    if os.getenv("DATABASE_URL"):
        with tx() as db:
            for sql in ddl.replace("id INTEGER PRIMARY KEY, project TEXT, action TEXT","id BIGSERIAL PRIMARY KEY, project TEXT, action TEXT").split(";"):
                if sql.strip(): db.execute(sql)
    else:
        with sqlite3.connect(DB) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(ddl)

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
    db.execute("INSERT INTO history VALUES(?,?,?) ON CONFLICT(project,revision) DO UPDATE SET payload=excluded.payload",(row["id"],rev,encoded))
    audit(db,row["id"],state)
    db.execute("INSERT INTO events(id,project,event) VALUES(?,?,?)",(uuid.uuid4().hex,row["id"],json.dumps({"project":row["id"],"revision":rev,"state":state})))
