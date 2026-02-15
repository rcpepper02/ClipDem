from fastapi import FastAPI
import redis
from pydantic import BaseModel
import json
import uuid

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

app = FastAPI()

TTL_TIME = 3600
QUEUE_KEY = "jobs:ingest"
STATUS_PREFIX = "status:"
RESULTS_PREFIX = "result:"

class InPayload(BaseModel):
    user_id: str
    file: str

@app.post("/ingest")
def ingest(payload: InPayload):
    job_id = str(uuid.uuid4())

    job = {
        "job_id": job_id,
        "user_id": payload.user_id,
        "file": payload.file,
    }

    r.setex(f"status{job_id}", TTL_TIME, "queued")

    r.lpush("QUEUE_KEY",json.dumps(job))

    return {"job_id": job_id, "status": "queued"}

@app.get("/status/{job_id}")
def status(job_id: str):
    st = r.get(f"{STATUS_PREFIX}{job_id}") or "unknown"
    return {"job_id": job_id, "status": st}

@app.get("/result/{job_id}")
def result(job_id: str):
    raw = r.get(f"{RESULTS_PREFIX}{job_id}")
    if not raw:
        return {"job_id": job_id, "ready": False}
    return {"job_id": job_id, "ready": True}
