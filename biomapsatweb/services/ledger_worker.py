"""ledger_worker — âncoras Merkle periódicas e exposição de provas de auditoria.

NATS: consome `audit.events` (append-only) e responde consultas `audit.proofs`.
Armazena localmente em /var/lib/biomapsatweb/ledger (volume soberano).
"""

from __future__ import annotations

import asyncio
import json
import os

from core.ledger import Ledger

NATS_URL = os.getenv("BSW_NATS_URL", "nats://brlia-nats:4222")
SUBJECT_EVENTS = "audit.events"
SUBJECT_PROOFS = "audit.proofs"


async def main() -> None:
    import nats

    ledger = Ledger(anchor_interval=8)
    nc = await nats.connect(NATS_URL)

    async def on_event(msg):
        event = json.loads(msg.data)
        ledger.append(event.get("event_type", "AUDIT"), **event.get("fields", {}))

    async def on_proof_request(msg):
        req = json.loads(msg.data)
        index = req["index"]
        proof = ledger.inclusion_proof(index)
        await nc.publish(
            msg.reply,
            json.dumps({"index": index, "proof": proof, "root": ledger.root()}).encode(),
        )

    await nc.subscribe(SUBJECT_EVENTS, cb=on_event)
    await nc.subscribe(SUBJECT_PROOFS, cb=on_proof_request)
    await asyncio.sleep(3600 * 24 * 365)


if __name__ == "__main__":
    asyncio.run(main())
