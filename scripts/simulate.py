"""Simule 500 ambulances envoyant leur position toutes les 5 s (environ 100 requêtes/s)."""
import json
import os
import random
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

URL = os.getenv("API_URL", "http://localhost:8000")
FLEET, INTERVAL, DURATION = 500, 5, int(os.getenv("DURATION", "60"))


def send(number, due):
    body = {
        "latitude": random.uniform(33.5, 37.0),
        "longitude": random.uniform(8.5, 10.5),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    req = urllib.request.Request(
        f"{URL}/ambulances/AMB-{number:03d}/position",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="PUT",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as res:
            res.read()
        ok = True
    except OSError:
        ok = False
    # Latence mesurée depuis l'heure d'envoi prévue (attente côté client comprise)
    return ok, (time.monotonic() - due) * 1000


total = FLEET * DURATION // INTERVAL
start = time.monotonic()
with ThreadPoolExecutor(max_workers=100) as pool:
    futures = []
    for i in range(total):
        due = start + i * INTERVAL / FLEET
        time.sleep(max(0, due - time.monotonic()))
        futures.append(pool.submit(send, i % FLEET + 1, due))
    results = [f.result() for f in futures]

elapsed = time.monotonic() - start
latencies = sorted(ms for _, ms in results)
errors = sum(not ok for ok, _ in results)
p95 = latencies[int(0.95 * (len(latencies) - 1))]
print(f"{total} requêtes en {elapsed:.1f} s ({total / elapsed:.0f}/s)")
print(f"erreurs : {errors} | p95 : {p95:.0f} ms | max : {latencies[-1]:.0f} ms")
# Mêmes seuils que les alertes du plan de déploiement
raise SystemExit(0 if errors / total <= 0.01 and p95 <= 500 else 1)
