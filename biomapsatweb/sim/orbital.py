"""biomapsatweb-sim — simulador de constelação GEO+LEO (referência analítica).

Produção usa SGP4 (TLE). Aqui, propagação circular: GEO a 75°W (SGDC) e LEOs
nacionais em plano polar/52° para cobertura da Amazônia e faixa de fronteira.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from core.guard import Node

EARTH_RADIUS_M = 6_371_000.0


@dataclass
class Satellite:
    sat_id: str
    name: str
    altitude_m: float
    inclination_deg: float
    phase_deg: float
    raan_deg: float = 0.0
    orbit: str = "LEO"
    geo_longitude_deg: float = 0.0

    def position_at(self, t_s: float) -> tuple[float, float, float]:
        """Retorna (lat_deg, lon_deg, alt_m) no tempo t_s (s desde epoch)."""
        if self.orbit == "GEO":
            return 0.0, self.geo_longitude_deg, self.altitude_m
        omega = 2 * math.pi * 86400.0 / self._period_s()
        u = math.radians(self.phase_deg) + omega * t_s
        inc = math.radians(self.inclination_deg)
        raan = math.radians(self.raan_deg)
        x_orb = math.cos(u)
        y_orb = math.sin(u)
        x = x_orb
        y = y_orb * math.cos(inc)
        z = y_orb * math.sin(inc)
        lat = math.degrees(math.asin(max(-1.0, min(1.0, z))))
        lon = math.degrees(math.atan2(y, x)) + math.degrees(raan)
        lon = (lon + 5.0e-4 * t_s * 86400.0 / self._period_s() * 360.0 / 86400.0) % 360.0 - 180.0
        return lat, lon, self.altitude_m

    def _period_s(self) -> float:
        r = EARTH_RADIUS_M + self.altitude_m
        mu = 3.986004418e14
        return 2 * math.pi * math.sqrt(r ** 3 / mu)

    def to_node(self, t_s: float) -> Node:
        lat, lon, alt = self.position_at(t_s)
        return Node(node_id=self.sat_id, jurisdiction="BR", lat=lat, lon=lon, altitude_m=alt)


def visible_from(ground: Node, sat: Node, min_elevation_deg: float = 5.0) -> bool:
    """Visada geométrica simples por distância e elevação mínima."""
    ground_r = EARTH_RADIUS_M + ground.altitude_m
    g1, g2 = math.radians(ground.lat), math.radians(ground.lon)
    s1, s2 = math.radians(sat.lat), math.radians(sat.lon)
    cos_angle = (
        math.sin(g1) * math.sin(s1)
        + math.cos(g1) * math.cos(s1) * math.cos(s2 - g2)
    )
    cos_angle = max(-1.0, min(1.0, cos_angle))
    central = math.acos(cos_angle)
    if sat.altitude_m > 1_000_000:
        return central <= math.radians(80.0)
    horizon = math.acos(ground_r / (ground_r + sat.altitude_m))
    return central <= horizon - math.radians(max(0.0, min_elevation_deg - 5.0))


@dataclass
class Constellation:
    satellites: list[Satellite] = field(default_factory=list)

    @classmethod
    def brazil_reference(cls) -> "Constellation":
        sats = [
            Satellite("SGDC", "SGDC-1 (GEO 75W)", 35_786_000.0, 0.05, 0.0, raan_deg=255.0,
                      orbit="GEO", geo_longitude_deg=-75.0),
        ]
        for i in range(6):
            sats.append(
                Satellite(
                    f"LEO-{i + 1:02d}",
                    f"LEO nacional {i + 1}",
                    550_000.0,
                    52.0,
                    phase_deg=i * 60.0,
                    raan_deg=i * 30.0,
                    orbit="LEO",
                )
            )
        return cls(satellites=sats)

    def positions_at(self, t_s: float) -> list[Node]:
        return [s.to_node(t_s) for s in self.satellites]

    def visible(self, ground: Node, sat: Node, min_elevation_deg: float = 5.0) -> bool:
        return visible_from(ground, sat, min_elevation_deg)


def latency_ms(src: Node, dst: Node) -> float:
    """Latência de propagação entre dois nós (km / c), sem filas."""
    from core.geo_router import great_circle_distance_m

    ground = great_circle_distance_m(src.lat, src.lon, dst.lat, dst.lon)
    d_alt = dst.altitude_m - src.altitude_m
    dist = math.sqrt(ground ** 2 + d_alt ** 2)
    return dist / 299_792_458.0 * 1000.0
