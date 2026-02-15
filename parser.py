import redis
import json
from demoparser2 import DemoParser

from app import QUEUE_KEY, RESULTS_PREFIX, STATUS_PREFIX, TTL_TIME

r = redis.Redis(host="redis", port=6379, decode_responses=True)

QUEUE_KEY = "jobs:ingest"
RESULTS_PREFIX = "result:"
STATUS_PREFIX = "status:"
TTL_TIME = 3600

def parseDemo(job: dict) -> dict:
    demo = job["file"]
    parser = DemoParser(demo)



def main():
    while True:
        _, raw = r.brpop(QUEUE_KEY)
        job = json.loads(raw)

        job_id = job["job_id"]
        r.setex(f"{STATUS_PREFIX}{job_id}", TTL_TIME, "running")

        try:
            out = parseDemo(job)
            r.setex(f"{RESULTS_PREFIX}{job_id}", TTL_TIME, json.dumps(out))
            r.setex(f"{STATUS_PREFIX}{job_id}", TTL_TIME, "done")
        except Exception as e:
            r.setex(f"{STATUS_PREFIX}{job_id}", TTL_TIME, f"error:{type(e).__name__}")

if __name__ == "__main__":
    main()
