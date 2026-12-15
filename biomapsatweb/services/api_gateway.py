"""api_gateway — BFF do portal: WebSocket /ws/telemetry e REST /api/v1.

Publica telemetria de posições, conexões, alertas e heatmap do NATS para o portal.
Requer: fastapi, uvicorn, nats-py (instalar via requirements.txt).
"""

from __future__ import annotations

import asyncio
import json
import os

from fastapi import FastAPI, WebSocket, WebSocketDisconnect

NATS_URL = os.getenv("BSW_NATS_URL", "nats://brlia-nats:4222")
TELEMETRY_SUBJECTS = (
    "telemetry.positions",
    "telemetry.connections",
    "fusion.tracks",
    "amazonia.heatmap",
    "alerts.events",
)

app = FastAPI(title="BioMapSatWeb API", version="1.0.0")
_nats_client = None


async def _connect_nats():
    global _nats_client
    if _nats_client is None:
        import nats

        _nats_client = await nats.connect(NATS_URL)
    return _nats_client


@app.get("/api/v1/health")
async def health() -> dict:
    return {"status": "ok", "service": "biomapsatweb-api"}


@app.websocket("/ws/telemetry")
async def ws_telemetry(ws: WebSocket) -> None:
    await ws.accept()
    nc = await _connect_nats()

    async def handler(msg):
        try:
            await ws.send_text(msg.data.decode())
        except Exception:
            pass

    subs = [await nc.subscribe(subject, cb=handler) for subject in TELEMETRY_SUBJECTS]
    try:
        while True:
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass
    finally:
        for sub in subs:
            await sub.unsubscribe()


def publish_example() -> None:
    """Exemplo do contrato NATS consumido pelo portal."""
    print(json.dumps({
        "type": "positions",
        "data": [{"id": "SGDC", "lat": 0.0, "lon": -75.0, "alt": 35_786_000}],
    }))
