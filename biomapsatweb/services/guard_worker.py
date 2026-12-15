"""guard_worker — serviço de soberania: consome pedidos de rota e aplica o guard.

NATS: recebe `routing.requests` (pacote BSW serializado + candidatos), responde
`routing.decisions`. Sem contato NATS (modo degradado), roda uma verificação local.
"""

from __future__ import annotations

import asyncio
import json
import os

from core.guard import Guard, Node
from core.packet import parse

NATS_URL = os.getenv("BSW_NATS_URL", "nats://brlia-nats:4222")
SUBJECT_REQUESTS = "routing.requests"
SUBJECT_DECISIONS = "routing.decisions"


def evaluate(message: dict, guard: Guard | None = None) -> dict:
    guard = guard or Guard()
    pkt = parse(bytes.fromhex(message["packet_hex"]))
    candidates = [Node(**n) for n in message.get("candidates", [])]
    allowed = [n.node_id for n in guard.filter_candidates(pkt, candidates)]
    return {
        "packet_hash": pkt.payload_hash.hex(),
        "allowed_nodes": allowed,
        "violations": guard.violations[-len(candidates):],
    }


async def main() -> None:
    import nats

    guard = Guard()
    nc = await nats.connect(NATS_URL)

    async def on_request(msg):
        result = evaluate(json.loads(msg.data), guard)
        await nc.publish(msg.reply or SUBJECT_DECISIONS, json.dumps(result).encode())

    await nc.subscribe(SUBJECT_REQUESTS, cb=on_request)
    await asyncio.sleep(3600 * 24 * 365)


if __name__ == "__main__":
    asyncio.run(main())
