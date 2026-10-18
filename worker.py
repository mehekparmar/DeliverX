import requests
import time
import sys

# Usage: python worker.py 1   (or 2 or 3)
WORKER_ID = int(sys.argv[1]) if len(sys.argv) > 1 else 1
SERVER = "http://127.0.0.1:8080"

print(f"🛵 Worker {WORKER_ID} starting up...")
print(f"📡 Sending heartbeat to {SERVER} every 3 seconds")
print(f"Press Ctrl+C to simulate worker failure\n")

while True:
    try:
        r = requests.post(f"{SERVER}/heartbeat/{WORKER_ID}", timeout=2)
        print(f"[{time.strftime('%H:%M:%S')}] Worker {WORKER_ID} ✅ heartbeat sent")
    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] Worker {WORKER_ID} ❌ cannot reach server: {e}")
    time.sleep(3)
