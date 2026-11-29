import os
from datetime import datetime, timedelta, timezone
from typing import Literal

import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import AwareDatetime, BaseModel, Field

app = FastAPI(title="AmbuLink - API de test")

Status = Literal["disponible", "en_mission", "maintenance"]


class StatusUpdate(BaseModel):
    status: Status


class Position(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    recorded_at: AwareDatetime


def connect():
    # Une connexion par requête : suffisant pour ce test (pool à prévoir en production)
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        dbname=os.environ["DB_NAME"],
        connect_timeout=3,
        row_factory=dict_row,
    )


@app.get("/health")
def health():
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
    except psycopg.Error:
        raise HTTPException(503, "base de données indisponible")
    return {"status": "ok"}


@app.get("/ambulances")
def list_ambulances():
    with connect() as conn:
        return conn.execute("SELECT * FROM ambulances ORDER BY id").fetchall()


@app.patch("/ambulances/{code}")
def update_status(code: str, body: StatusUpdate):
    with connect() as conn:
        row = conn.execute(
            "UPDATE ambulances SET status = %s, updated_at = now() WHERE code = %s RETURNING *",
            (body.status, code),
        ).fetchone()
    if row is None:
        raise HTTPException(404, "ambulance introuvable")
    return row


@app.put("/ambulances/{code}/position")
def update_position(code: str, body: Position):
    # Une horloge en avance bloquerait toutes les positions suivantes
    if body.recorded_at > datetime.now(timezone.utc) + timedelta(minutes=1):
        raise HTTPException(422, "recorded_at est dans le futur")
    with connect() as conn:
        # Après une coupure réseau, une ancienne position ne doit pas écraser une récente
        updated = conn.execute(
            """UPDATE ambulances
               SET latitude = %s, longitude = %s, position_at = %s, updated_at = now()
               WHERE code = %s AND (position_at IS NULL OR position_at < %s)""",
            (body.latitude, body.longitude, body.recorded_at, code, body.recorded_at),
        ).rowcount
        if not updated and not conn.execute(
            "SELECT 1 FROM ambulances WHERE code = %s", (code,)
        ).fetchone():
            raise HTTPException(404, "ambulance introuvable")
    return {"applied": bool(updated)}
