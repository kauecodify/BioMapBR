"""Adaptadores de sensores/C2 — traduzem protocolos proprietários para eventos BSW.

Cada adaptador expõe `poll()` retornando eventos no contrato comum do edge
(ver docs/04-integracao-sensores-c2.md). I/O real (gRPC/TCP/serial) é injetado
em produção; aqui fica o contrato e o mapeamento de QoS/soberania.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterator


@dataclass
class AdapterDefinition:
    sensor_id: str
    equipment: str
    transport: str
    qos: str
    classification: str = "SOBERANO"


ADAPTERS: dict[str, AdapterDefinition] = {
    "saber": AdapterDefinition("SABER-SENTIR-M20-01", "SABER SENTIR-M20 (SAR X)", "gRPC", "ALERTA"),
    "oth": AdapterDefinition("OTH-0200-SKYWAVE-01", "OTH 0200 Skywave (IACIT)", "TCP/UDP", "ALERTA"),
    "xsis": AdapterDefinition("XSIS-222A-01", "XSIS 222A EO/IR (Xmobots)", "gRPC/RTSP", "VIDEO"),
    "atena": AdapterDefinition("ATENA-01", "Alça Optrônica ATENA (ARES)", "Serial/Eth", "ALERTA"),
    "monuv": AdapterDefinition("MONUV-VMS-01", "Monuv VMS", "API/RTSP", "VIDEO"),
    "torchx": AdapterDefinition("TORCH-X-C2-01", "AEL Torch-X C2", "gRPC", "C2"),
    "shelter": AdapterDefinition("SHELTER-C2-01", "Xmobots Shelter C2 tático", "gRPC", "C2"),
    "antidrone": AdapterDefinition("ANTIDRONE-01", "DroneBlocker/SIMAD/ReDrone", "Eventos", "ALERTA"),
    "asense": AdapterDefinition("ASENSE-PERIM-01", "A\\SENSE perímetro fibra", "Eventos", "TELEMETRIA"),
}


def map_event(adapter_key: str, raw: dict) -> dict:
    """Converte leitura bruta do equipamento no evento comum do edge."""
    d = ADAPTERS[adapter_key]
    return {
        "sensor_id": d.sensor_id,
        "equipment": d.equipment,
        "tipo": raw.get("tipo", "LEITURA"),
        "lat": raw["lat"],
        "lon": raw["lon"],
        "ts_ns": raw["ts_ns"],
        "payload": raw.get("payload", {}),
        "classification": d.classification,
        "qos": d.qos,
    }


def iter_events(transport: Callable[[], Iterator[dict]], adapter_key: str) -> Iterator[dict]:
    for raw in transport():
        yield map_event(adapter_key, raw)
