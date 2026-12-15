"""biomapsatweb-guard — verificação de soberania e geo-fencing por salto."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

from .packet import BSWPacket, SovereigntyMeta


class GuardViolation(Exception):
    def __init__(self, packet_hash: str, reason: str, attempted_node: str) -> None:
        super().__init__(reason)
        self.packet_hash = packet_hash
        self.reason = reason
        self.attempted_node = attempted_node


@dataclass
class JurisdictionRegion:
    """Polígono de referência (lat/lon). Produção usa shapefiles IBGE."""

    name: str
    polygon: Sequence[tuple]

    def contains(self, lat: float, lon: float) -> bool:
        poly = list(self.polygon)
        inside = False
        n = len(poly)
        for i in range(n):
            lat1, lon1 = poly[i]
            lat2, lon2 = poly[(i + 1) % n]
            if (lon1 > lon) != (lon2 > lon):
                cross_lat = (lat2 - lat1) * (lon - lon1) / (lon2 - lon1) + lat1
                if lat < cross_lat:
                    inside = not inside
        return inside


# Polígono simplificado do território brasileiro (referência apenas; produção: IBGE)
BRAZIL_APPROX = JurisdictionRegion(
    name="BR",
    polygon=[
        (5.27, -60.16), (4.35, -51.99), (-1.32, -44.32), (-7.55, -34.80),
        (-18.06, -39.60), (-25.51, -48.12), (-33.75, -53.38), (-30.20, -57.63),
        (-22.20, -54.66), (-19.30, -57.60), (-11.05, -69.50), (-4.25, -69.95),
        (-4.20, -70.02), (1.42, -70.02), (1.68, -66.87),
    ],
)


@dataclass
class Node:
    node_id: str
    jurisdiction: str
    lat: float
    lon: float
    altitude_m: float = 0.0
    is_ground_station: bool = False


class Guard:
    """Avalia cada salto de roteamento contra as políticas de soberania do pacote."""

    def __init__(self, regions: Iterable[JurisdictionRegion] = (BRAZIL_APPROX,)) -> None:
        self.regions = {r.name: r for r in regions}
        self.violations: list[dict] = []

    def _in_allowed_region(self, lat: float, lon: float, allowed: Sequence[str]) -> bool:
        return any(
            self.regions[name].contains(lat, lon) for name in allowed if name in self.regions
        )

    def check_node(self, packet: BSWPacket, node: Node) -> bool:
        """Retorna True se o nó pode receber/encaminhar o pacote; senão levanta GuardViolation."""
        meta: SovereigntyMeta = packet.sovereignty
        packet_hash = packet.payload_hash.hex()

        if meta.classification != "SOBERANO":
            return True

        in_allowed = self._in_allowed_region(node.lat, node.lon, meta.allowed_transit)
        jurisdiction_ok = node.jurisdiction in meta.allowed_transit

        if node.altitude_m > 100_000 and not node.is_ground_station:
            # Trânsito orbital: satélite LEO sobrevoando território estrangeiro NÃO
            # viola jurisdição (violação ocorre no downlink/armazenamento em solo
            # estrangeiro ou em GEO fora do arco nacional). Verifica-se então apenas
            # a jurisdição do operador do nó.
            if not jurisdiction_ok:
                violation = {
                    "event_type": "GUARD_VIOLATION",
                    "packet_hash": packet_hash,
                    "attempted_node": node.node_id,
                    "node_jurisdiction": node.jurisdiction,
                    "allowed_transit": list(meta.allowed_transit),
                    "reason": "nó orbital operado fora da jurisdição permitida",
                }
                self.violations.append(violation)
                raise GuardViolation(packet_hash, violation["reason"], node.node_id)
            return True

        if not (in_allowed and jurisdiction_ok):
            violation = {
                "event_type": "GUARD_VIOLATION",
                "packet_hash": packet_hash,
                "attempted_node": node.node_id,
                "node_jurisdiction": node.jurisdiction,
                "allowed_transit": list(meta.allowed_transit),
                "reason": "fora da jurisdição permitida",
            }
            self.violations.append(violation)
            raise GuardViolation(packet_hash, violation["reason"], node.node_id)

        return True

    def filter_candidates(self, packet: BSWPacket, candidates: Iterable[Node]) -> list[Node]:
        """Filtra nós candidatos, bloqueando (e registrando) os que violam a soberania."""
        allowed = []
        for node in candidates:
            try:
                if self.check_node(packet, node):
                    allowed.append(node)
            except GuardViolation:
                continue
        return allowed
