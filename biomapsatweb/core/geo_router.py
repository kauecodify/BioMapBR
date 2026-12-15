"""biomapsatweb-core — roteador geo-consciente multi-órbita com fila DTN."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable

from .guard import Guard, Node
from .packet import BSWPacket, QoSClass

C_LIGHT_M_S = 299_792_458.0
EARTH_RADIUS_M = 6_371_000.0

QOS_WEIGHTS = {
    QoSClass.C2: {"latency": 1.0, "congestion": 0.3, "hops": 0.2},
    QoSClass.ALERTA: {"latency": 0.8, "congestion": 0.4, "hops": 0.3},
    QoSClass.VIDEO: {"latency": 0.4, "congestion": 0.8, "hops": 0.4},
    QoSClass.TELEMETRIA: {"latency": 0.2, "congestion": 0.6, "hops": 0.5},
    QoSClass.AUDITORIA: {"latency": 0.1, "congestion": 0.2, "hops": 0.2},
}


def great_circle_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


@dataclass
class LinkState:
    node_id: str
    queue_bytes: int = 0
    capacity_bps: float = 1e9
    contact: bool = True


@dataclass
class RoutingDecision:
    next_node: str
    forwarded: bool
    latency_ms: float
    queued_dtn: bool = False
    route: list = field(default_factory=list)


class GeoRouter:
    """Roteador geo-consciente: guarda soberania (guard), escolhe próximo salto por QoS
    e usa fila DTN (store-and-forward) quando o contato não está ativo."""

    def __init__(self, guard: Guard, ledger=None) -> None:
        self.guard = guard
        self.ledger = ledger
        self.link_states: dict[str, LinkState] = {}

    def set_link_state(self, state: LinkState) -> None:
        self.link_states[state.node_id] = state

    def _latency_ms(self, src: Node, dst: Node, state: LinkState | None) -> float:
        ground_dist = great_circle_distance_m(src.lat, src.lon, dst.lat, dst.lon)
        d_alt = dst.altitude_m - src.altitude_m
        dist = math.sqrt(ground_dist ** 2 + d_alt ** 2)
        latency = dist / C_LIGHT_M_S * 1000.0
        if state is not None and state.capacity_bps > 0:
            latency += state.queue_bytes * 8 / state.capacity_bps * 1000.0
        return latency

    def _cost(self, packet: BSWPacket, src: Node, dst: Node) -> float:
        state = self.link_states.get(dst.node_id)
        w = QOS_WEIGHTS[packet.qos_class]
        latency = self._latency_ms(src, dst, state)
        congestion = (state.queue_bytes / max(state.capacity_bps, 1.0)) if state else 0.0
        return w["latency"] * latency + w["congestion"] * congestion * 1e3 + w["hops"]

    def route(
        self,
        packet: BSWPacket,
        current_node: Node,
        candidates: Iterable[Node],
        destination: Node,
    ) -> RoutingDecision:
        """Escolhe o próximo salto. Pacotes SOBERANO jamais saem da jurisdição permitida;
        sem contato ativo, o pacote entra em fila DTN (store-and-forward)."""
        if packet.ttl_hops <= 0:
            raise RuntimeError("TTL expirado")

        candidate_list = list(candidates)
        filtered = self.guard.filter_candidates(packet, candidate_list)
        if not filtered:
            raise RuntimeError("nenhum candidato sobreviveu ao filtro de soberania")

        def towards_destination(n: Node) -> float:
            return great_circle_distance_m(n.lat, n.lon, destination.lat, destination.lon)

        def score(n: Node) -> float:
            cost = self._cost(packet, current_node, n)
            progress = towards_destination(n)
            state = self.link_states.get(n.node_id)
            no_contact_penalty = 0.0 if (state.contact if state else True) else 1e6
            return cost + progress / 1e6 + no_contact_penalty

        next_node = min(filtered, key=score)
        state = self.link_states.get(next_node.node_id)
        latency = self._latency_ms(current_node, next_node, state)
        has_contact = state.contact if state else True

        forwarded = has_contact
        queued_dtn = not has_contact
        route = [current_node.node_id, next_node.node_id]

        if self.ledger is not None:
            self.ledger.append(
                event_type="ROUTE_DECISION",
                node_id=current_node.node_id,
                packet_hash=packet.payload_hash.hex(),
                route=route,
                policy="geofence+qos",
                queued_dtn=queued_dtn,
            )

        return RoutingDecision(
            next_node=next_node.node_id,
            forwarded=forwarded,
            latency_ms=round(latency, 3),
            queued_dtn=queued_dtn,
            route=route,
        )
