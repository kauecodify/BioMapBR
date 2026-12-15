"""Pacote BSW v1 — formato binário do BioMapSatWeb (ver docs/02-protocolos.md).

Cabeçalho de 148 bytes + metadados de soberania + payload. Assinatura no modo de
referência usa HMAC-SHA256 (PQC); produção usa ML-DSA via core/pqc.py.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import struct
from dataclasses import dataclass, field
from enum import IntEnum

MAGIC = b"BSW1"
VERSION = 1
HEADER_FMT = "<4sBBBB16s16sQI32s64sH"
HEADER_SIZE = struct.calcsize(HEADER_FMT)  # 148

SIG_KEY = b"biomapsatweb-reference-signing-key"


class QoSClass(IntEnum):
    C2 = 0
    ALERTA = 1
    VIDEO = 2
    TELEMETRIA = 3
    AUDITORIA = 4


FLAG_SOBERANO = 0b0001
FLAG_CRIPTOGRAFADO = 0b0010
FLAG_FRAGMENTADO = 0b0100
FLAG_MULTICAST = 0b1000


@dataclass
class SovereigntyMeta:
    classification: str = "SOBERANO"
    origin_country: str = "BR"
    allowed_jurisdictions: tuple = ("BR",)
    allowed_transit: tuple = ("BR",)
    personal_data: bool = False
    legal_basis: str = "defesa_nacional"

    def to_json(self) -> bytes:
        return json.dumps(
            {
                "classification": self.classification,
                "origin_country": self.origin_country,
                "allowed_jurisdictions": list(self.allowed_jurisdictions),
                "allowed_transit": list(self.allowed_transit),
                "lgpd": {"personal_data": self.personal_data, "legal_basis": self.legal_basis},
            },
            sort_keys=True,
        ).encode()

    @classmethod
    def from_json(cls, raw: bytes) -> "SovereigntyMeta":
        d = json.loads(raw)
        lgpd = d.get("lgpd", {})
        return cls(
            classification=d.get("classification", "RESTRITO"),
            origin_country=d.get("origin_country", "BR"),
            allowed_jurisdictions=tuple(d.get("allowed_jurisdictions", ("BR",))),
            allowed_transit=tuple(d.get("allowed_transit", ("BR",))),
            personal_data=bool(lgpd.get("personal_data", False)),
            legal_basis=lgpd.get("legal_basis", "desconhecida"),
        )


@dataclass
class BSWPacket:
    qos_class: QoSClass
    source_node_id: bytes
    dest_node_id: bytes
    timestamp_ns: int
    payload: bytes
    sovereignty: SovereigntyMeta = field(default_factory=SovereigntyMeta)
    flags: int = FLAG_SOBERANO
    ttl_hops: int = 16
    signature: bytes = b""

    def __post_init__(self) -> None:
        if len(self.source_node_id) != 16 or len(self.dest_node_id) != 16:
            raise ValueError("node ids devem ter 16 bytes")
        if self.sovereignty.classification == "SOBERANO":
            self.flags |= FLAG_SOBERANO

    @property
    def payload_hash(self) -> bytes:
        return hashlib.sha256(self.payload).digest()

    def _signed_bytes(self) -> bytes:
        return (
            self.header_without_signature()
            + struct.pack("<H", len(self.sovereignty.to_json()))
            + self.sovereignty.to_json()
            + self.payload_hash
        )

    def header_without_signature(self) -> bytes:
        meta = self.sovereignty.to_json()
        return struct.pack(
            HEADER_FMT,
            MAGIC,
            VERSION,
            int(self.qos_class),
            self.flags,
            self.ttl_hops,
            self.source_node_id,
            self.dest_node_id,
            self.timestamp_ns,
            len(self.payload),
            b"\x00" * 32,
            b"\x00" * 64,
            len(meta),
        )

    def sign(self, key: bytes = SIG_KEY) -> None:
        self.signature = hmac.new(key, self._signed_bytes(), hashlib.sha256).digest()

    def verify(self, key: bytes = SIG_KEY) -> bool:
        if not self.signature:
            return False
        expected = hmac.new(key, self._signed_bytes(), hashlib.sha256).digest()
        return hmac.compare_digest(expected, self.signature)

    def serialize(self) -> bytes:
        meta = self.sovereignty.to_json()
        header = struct.pack(
            HEADER_FMT,
            MAGIC,
            VERSION,
            int(self.qos_class),
            self.flags,
            self.ttl_hops,
            self.source_node_id,
            self.dest_node_id,
            self.timestamp_ns,
            len(self.payload),
            self.payload_hash,
            self.signature,
            len(meta),
        )
        return header + meta + self.payload


def parse(data: bytes, verify_signature: bool = True, key: bytes = SIG_KEY) -> BSWPacket:
    header = data[:HEADER_SIZE]
    if len(header) != HEADER_SIZE:
        raise ValueError("cabeçalho BSW truncado")
    (magic, version, qos_raw, flags, ttl, src, dst, ts_ns, payload_len,
     payload_hash, signature, meta_len) = struct.unpack(HEADER_FMT, header)
    if magic != MAGIC:
        raise ValueError("magic inválido")
    if version != VERSION:
        raise ValueError(f"versão BSW incompatível: {version}")
    meta_raw = data[HEADER_SIZE:HEADER_SIZE + meta_len]
    if len(meta_raw) != meta_len:
        raise ValueError("metadados de soberania truncados")
    payload = data[HEADER_SIZE + meta_len:]
    if len(payload) != payload_len:
        raise ValueError("tamanho de payload divergente")
    if hashlib.sha256(payload).digest() != payload_hash:
        raise ValueError("hash do payload não confere (integridade)")
    pkt = BSWPacket(
        qos_class=QoSClass(qos_raw),
        source_node_id=src,
        dest_node_id=dst,
        timestamp_ns=ts_ns,
        payload=payload,
        sovereignty=SovereigntyMeta.from_json(meta_raw),
        flags=flags,
        ttl_hops=ttl,
        signature=signature[:32],
    )
    if verify_signature and not pkt.verify(key):
        raise ValueError("assinatura inválida")
    return pkt
