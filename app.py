from idlelib.outwin import file_line_pats

from fastapi import FastAPI, UploadFile, File, HTTPException
import redis
from pydantic import BaseModel
import json
import uuid
from pathlib import Path

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

app = FastAPI()

TTL_TIME = 3600
QUEUE_KEY = "jobs:ingest"
STATUS_PREFIX = "status:"
RESULTS_PREFIX = "result:"
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class InPayload(BaseModel):
    user_id: str
    file: str

@app.post("/uploaddemo")
def upload(file: UploadFile = File(...)):
    demo_id = str(uuid.uuid4())
    save_path = UPLOAD_DIR / f"{demo_id}.dem"

    payload = {
        "demo_id": demo_id,
        "path": str(save_path)
    }

    try:
        with open(file.filename, "wb") as f:
            while contents := file.file.read(1024 * 1024):
                f.write(contents)
    except Exception:
        raise HTTPException(status_code=400, detail="Upload file failed")
    finally:
        file.file.close()

    p = Path(file.filename)
    p.rename(save_path)
    r.lpush("QUEUE_KEY", str(save_path))

    return {"message": "Uploaded successfully", "demo_id": demo_id}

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

@app.get("/status/{demo_id}")
def status(demo_id: str):
    st = r.get(f"{STATUS_PREFIX}{demo_id}") or "unknown"
    return {"demo_id": demo_id, "status": st}

@app.get("/result/{demo_id}")
def result(demo_id: str):
    raw = r.get(f"{RESULTS_PREFIX}{demo_id}")
    if not raw:
        return {"demo_id": demo_id, "ready": False}
    return {"demo_id": demo_id, "ready": True}