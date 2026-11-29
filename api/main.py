import os
from typing import Literal

import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel

app = FastAPI(title="AmbuLink - API de test")

Status = Literal["disponible", "en_mission", "maintenance"]


class StatusUpdate(BaseModel):
    status: Status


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
