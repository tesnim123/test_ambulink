-- Données entièrement fictives
CREATE TABLE ambulances (
    id         SERIAL PRIMARY KEY,
    code       VARCHAR(10) UNIQUE NOT NULL,
    status     VARCHAR(20) NOT NULL CHECK (status IN ('disponible', 'en_mission', 'maintenance')),
    latitude   DOUBLE PRECISION NOT NULL CHECK (latitude BETWEEN -90 AND 90),
    longitude  DOUBLE PRECISION NOT NULL CHECK (longitude BETWEEN -180 AND 180),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO ambulances (code, status, latitude, longitude) VALUES
    ('AMB-001', 'disponible',  36.8065, 10.1815),
    ('AMB-002', 'en_mission',  36.8625, 10.1956),
    ('AMB-003', 'maintenance', 35.8256, 10.6370);
