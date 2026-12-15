"""biomapsatweb-edge — agente de borda: coleta, marca e envia pacotes BSW.

Rodando em terminais/sensores (ESP32/ARM via MicroPython-like, ARM/x86 completo),
aplica pré-processamento, marcação de soberania e assinatura PQC de referência.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass

from core.guard import Node
from core.packet import BSWPacket, QoSClass, SovereigntyMeta


@dataclass
class EdgeConfig:
    sensor_id: str
    self_node: Node
    dest_node: Node
    classification: str = "SOBERANO"
    max_queue_bytes: int = 4 * 1024 * 1024


class EdgeAgent:
    """Coleta eventos dos adaptadores, cria pacote BSW assinado e entrega ao roteador."""

    def __init__(self, config: EdgeConfig) -> None:
        self.config = config
        self.queue: list[bytes] = []

    def emit(self, evento: dict) -> BSWPacket:
        sensor = self.config.sensor_id
        payload = json.dumps({"sensor": sensor, **evento}, sort_keys=True).encode()
        qos = QoSClass[evento.get("qos", "TELEMETRIA")]
        pkt = BSWPacket(
            qos_class=qos,
            source_node_id=self.config.self_node.node_id.encode()[:16].ljust(16, b"\x00"),
            dest_node_id=self.config.dest_node.node_id.encode()[:16].ljust(16, b"\x00"),
            timestamp_ns=time.time_ns(),
            payload=payload,
            sovereignty=SovereigntyMeta(classification=self.config.classification),
        )
        pkt.sign()
        return pkt

    def enqueue(self, pkt: BSWPacket) -> None:
        """Fila DTN local para janelas sem visada (store-and-forward)."""
        self.queue.append(pkt.serialize())
        if sum(len(b) for b in self.queue) > self.config.max_queue_bytes:
            self.queue.pop(0)

    def drain(self) -> list[bytes]:
        out, self.queue = self.queue, []
        return out
