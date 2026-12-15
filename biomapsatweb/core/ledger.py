"""biomapsatweb-ledger — log imutável Merkle append-only para auditoria judicial."""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field


def _leaf_hash(event: dict) -> bytes:
    canonical = json.dumps(event, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(b"\x00" + canonical).digest()


def _node_hash(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


@dataclass
class Anchor:
    index: int
    root_hex: str
    leaf_count: int
    timestamp_ns: int
    signature: bytes = b""

    def to_dict(self) -> dict:
        return {
            "index": self.index,
            "root": self.root_hex,
            "leaf_count": self.leaf_count,
            "timestamp_ns": self.timestamp_ns,
            "signature": self.signature.hex(),
        }


@dataclass
class Ledger:
    """Log append-only. Folhas = eventos de roteamento/auditoria; âncoras = raízes
    Merkle assinadas periodicamente e replicadas em estações terrenas nacionais."""

    events: list[dict] = field(default_factory=list)
    leaves: list[bytes] = field(default_factory=list)
    anchors: list[Anchor] = field(default_factory=list)
    anchor_interval: int = 8
    signing_key: bytes = b"biomapsatweb-ledger-reference-key"

    def append(self, event_type: str, **fields) -> dict:
        event = {"event_type": event_type, "ts_ns": time.time_ns(), **fields}
        self.events.append(event)
        self.leaves.append(_leaf_hash(event))
        if len(self.leaves) % self.anchor_interval == 0:
            self.anchor()
        return event

    def _root_of(self, hashes: list[bytes]) -> bytes:
        level = list(hashes)
        while len(level) > 1:
            if len(level) % 2 == 1:
                level.append(level[-1])
            level = [_node_hash(level[i], level[i + 1]) for i in range(0, len(level), 2)]
        return level[0] if level else hashlib.sha256(b"\x00").digest()

    def root(self) -> str:
        return self._root_of(self.leaves).hex()

    def anchor(self, sign: bool = True) -> Anchor:
        sig = b""
        if sign:
            data = self.root().encode()
            sig = hashlib.sha256(self.signing_key + data).digest()
        anchor = Anchor(
            index=len(self.anchors),
            root_hex=self.root(),
            leaf_count=len(self.leaves),
            timestamp_ns=time.time_ns(),
            signature=sig,
        )
        self.anchors.append(anchor)
        return anchor

    def verify_anchor(self, anchor: Anchor, key: bytes | None = None) -> bool:
        """Reconstrói a raiz para leaf_count folhas e confere a assinatura da âncora."""
        if anchor.leaf_count > len(self.leaves):
            return False
        rebuilt = self._root_of(self.leaves[:anchor.leaf_count]).hex()
        if rebuilt != anchor.root_hex:
            return False
        if not anchor.signature:
            return False
        expected = hashlib.sha256((key or self.signing_key) + anchor.root_hex.encode()).digest()
        return expected == anchor.signature

    def inclusion_proof(self, index: int) -> list[tuple[str, str]]:
        """Caminho de Merkle [(side, hash_hex)] para a folha `index` (side: 'L' ou 'R')."""
        if index < 0 or index >= len(self.leaves):
            raise IndexError("índice fora do ledger")
        proof: list[tuple[str, str]] = []
        level = list(self.leaves)
        idx = index
        while len(level) > 1:
            if len(level) % 2 == 1:
                level.append(level[-1])
            if idx % 2 == 0:
                proof.append(("R", level[idx + 1].hex()))
            else:
                proof.append(("L", level[idx - 1].hex()))
            level = [_node_hash(level[i], level[i + 1]) for i in range(0, len(level), 2)]
            idx //= 2
        return proof

    def verify_inclusion(self, event: dict, index: int, proof: list[tuple[str, str]]) -> bool:
        current = _leaf_hash(event)
        for side, sibling_hex in proof:
            sibling = bytes.fromhex(sibling_hex)
            current = _node_hash(current, sibling) if side == "R" else _node_hash(sibling, current)
        return current.hex() == self.anchors[-1].root_hex if self.anchors else current.hex() == self.root()
