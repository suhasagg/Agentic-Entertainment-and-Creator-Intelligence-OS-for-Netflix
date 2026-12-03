"""Temporal durable per-job workflow, Kafka transaction-outbox dispatcher.
Run instead of polling workers when TEMPORAL_ADDRESS is set.
"""
import asyncio, os
from datetime import timedelta
from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.worker import Worker
from temporalio.common import RetryPolicy
from temporalio.exceptions import WorkflowAlreadyStartedError

@activity.defn
async def process_job(table: str, job_id: str) -> str:
    # The actual SQL claim is the side-effect fence. No automatic submit replay.
    def run():
        from . import store
        if table=="media_jobs":
            from .media_worker import one
            one(job_id)
        elif table=="jobs":
            from .worker import run_one
            run_one(job_id)
        else: raise ValueError("Invalid job table")
        with store.tx() as db:
            row=db.execute("SELECT state FROM "+table+" WHERE id=?",(job_id,)).fetchone()
        return row["state"] if row else "missing"
    return await asyncio.to_thread(run)

@workflow.defn
class CinemaJob:
    @workflow.run
    async def run(self,table:str,job_id:str)->str:
        for _ in range(720):
            state=await workflow.execute_activity(process_job,args=[table,job_id],start_to_close_timeout=timedelta(minutes=15),retry_policy=RetryPolicy(maximum_attempts=1))
            if state not in ("queued","polling"): return state
            await workflow.sleep(timedelta(seconds=10))
        return "polling-deadline-operator-review"

async def serve():
    from . import store
    store.init()
    c=await Client.connect(os.environ["TEMPORAL_ADDRESS"],namespace=os.getenv("TEMPORAL_NAMESPACE","default"))
    async with Worker(c,task_queue="cineverse-media",workflows=[CinemaJob],activities=[process_job]):
        while True:
            with store.tx() as db:
                pending=[("jobs",r["id"]) for r in db.execute("SELECT id FROM jobs WHERE state='queued' LIMIT 50")]
                pending += [("media_jobs",r["id"]) for r in db.execute("SELECT id FROM media_jobs WHERE state IN ('queued','polling') LIMIT 50")]
            for table,j in pending:
                try:
                    await c.start_workflow(CinemaJob.run,args=[table,j],id="cineverse-"+table+"-"+j,task_queue="cineverse-media",id_reuse_policy=__import__("temporalio.common",fromlist=["WorkflowIDReusePolicy"]).WorkflowIDReusePolicy.REJECT_DUPLICATE)
                except WorkflowAlreadyStartedError: pass
            await asyncio.sleep(3)

def kafka_outbox():
    from confluent_kafka import Producer
    from . import store
    import json,time
    store.init()
    p=Producer({"bootstrap.servers":os.environ["KAFKA_BOOTSTRAP"],"enable.idempotence":True,"acks":"all"})
    while True:
        with store.tx() as db:
            events=[dict(x) for x in db.execute("SELECT * FROM events WHERE sent=0 LIMIT 100")]
        for event in events:
            delivery=[]
            p.produce(os.getenv("KAFKA_TOPIC","cineverse.events"),key=event["project"],value=json.dumps({"event_id":event["id"],**json.loads(event["event"])}),on_delivery=lambda error,msg:delivery.append(error))
            if p.flush(15)==0 and delivery==[None]:
                with store.tx() as db: db.execute("UPDATE events SET sent=1 WHERE id=?",(event["id"],))
        time.sleep(2)

if __name__=="__main__":
    import sys
    if len(sys.argv)>1 and sys.argv[1]=="kafka": kafka_outbox()
    else: asyncio.run(serve())
