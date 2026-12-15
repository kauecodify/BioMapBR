"""satellite_svc + connection_svc — posições orbitais e latência entre pares.

Em produção: processos NATS separados. Aqui ficam as funções puras usadas
pelo simulador e pelo BFF, com o loop NATS documentado.
"""

from __future__ import annotations

from core.guard import Node
from core.geo_router import great_circle_distance_m
from sim.orbital import Constellation, latency_ms, visible_from


def positions_payload(constellation: Constellation, t_s: float, ground: Node) -> dict:
    sats = constellation.positions_at(t_s)
    return {
        "type": "positions",
        "data": [
            {
                "id": n.node_id,
                "lat": round(n.lat, 4),
                "lon": round(n.lon, 4),
                "alt": round(n.altitude_m),
                "visible": visible_from(ground, n),
            }
            for n in sats
        ],
    }


def connections_payload(constellation: Constellation, t_s: float, max_pairs: int | None = None) -> dict:
    sats = constellation.positions_at(t_s)
    conns = []
    for i in range(len(sats)):
        for j in range(i + 1, len(sats)):
            conns.append({
                "from": sats[i].node_id,
                "to": sats[j].node_id,
                "latencyMs": round(latency_ms(sats[i], sats[j]), 2),
                "distanceKm": round(
                    great_circle_distance_m(sats[i].lat, sats[i].lon, sats[j].lat, sats[j].lon) / 1000,
                    1,
                ),
            })
    conns.sort(key=lambda c: c["latencyMs"])
    if max_pairs:
        conns = conns[:max_pairs]
    return {"type": "connections", "data": conns}
