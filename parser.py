import os
import pathlib
import redis
import json
from demoparser2 import DemoParser
from pathlib import Path

from app import QUEUE_KEY, RESULTS_PREFIX, STATUS_PREFIX, TTL_TIME, UPLOAD_DIR

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)



def parseDemo(jobpath):
    parser = DemoParser(jobpath)

    # tick_data = parser.parse_ticks(wanted_props=["X", "Y"], ticks=[1500])
    t = range(10)
    tick_data = parser.parse_ticks(wanted_props=["X", "Y", "yaw"])
    tick_data = tick_data.reset_index()

    print(tick_data)
    return 1


def main():
    _, job_path = r.brpop(QUEUE_KEY)

    parseDemo(job_path)

    os.remove(job_path)

if __name__ == "__main__":
    main()
