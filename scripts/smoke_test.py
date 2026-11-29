"""Tests de bout en bout (modifie les données fictives)."""
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

URL = os.getenv("API_URL", "http://localhost:8000")


def call(method, path, body=None):
    req = urllib.request.Request(
        URL + path,
        data=json.dumps(body).encode() if body else None,
        headers={"Content-Type": "application/json"},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as res:
            return res.status, json.load(res)
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)


def check(name, ok):
    print("OK   " if ok else "ECHEC", name)
    if not ok:
        raise SystemExit(1)


def position(delta_seconds):
    moment = datetime.now(timezone.utc) + timedelta(seconds=delta_seconds)
    return {"latitude": 36.8, "longitude": 10.18, "recorded_at": moment.isoformat()}


check("santé", call("GET", "/health")[0] == 200)
check("500 ambulances", len(call("GET", "/ambulances")[1]) == 500)
check("changement de statut", call("PATCH", "/ambulances/AMB-001", {"status": "en_mission"})[0] == 200)
check("statut invalide refusé", call("PATCH", "/ambulances/AMB-001", {"status": "x"})[0] == 422)
check("position récente appliquée", call("PUT", "/ambulances/AMB-001/position", position(0))[1] == {"applied": True})
check("position ancienne ignorée", call("PUT", "/ambulances/AMB-001/position", position(-60))[1] == {"applied": False})
check("heure future refusée", call("PUT", "/ambulances/AMB-001/position", position(3600))[0] == 422)
check("ambulance inconnue", call("PUT", "/ambulances/AMB-999/position", position(0))[0] == 404)
