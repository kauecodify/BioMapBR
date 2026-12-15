"""Demo do simulador: rotas Manaus↔Brasília na constelação GEO+LEO nacional."""

from __future__ import annotations

from core.guard import Node
from core.geo_router import GeoRouter, LinkState
from core.guard import Guard
from core.ledger import Ledger
from core.packet import BSWPacket, QoSClass, SovereigntyMeta
from sim.orbital import Constellation, latency_ms


def main() -> None:
    constellation = Constellation.brazil_reference()
    guard = Guard()
    ledger = Ledger()
    router = GeoRouter(guard, ledger)

    manaus = Node("GW-MANAUS", "BR", -3.1190, -60.0217, 80.0, is_ground_station=True)
    brasilia = Node("GW-BRASILIA", "BR", -15.7942, -47.8822, 1100.0, is_ground_station=True)

    t_s = 0.0
    sats = constellation.positions_at(t_s)
    for sat in sats:
        router.set_link_state(LinkState(sat.node_id, contact=constellation.visible(manaus, sat)))

    pkt = BSWPacket(
        qos_class=QoSClass.C2,
        source_node_id=manaus.node_id.encode()[:16].ljust(16, b"\x00"),
        dest_node_id=brasilia.node_id.encode()[:16].ljust(16, b"\x00"),
        timestamp_ns=0,
        payload=b'{"alerta": "desmatamento", "setor": "AM-01"}',
        sovereignty=SovereigntyMeta(),
    )
    pkt.sign()

    print("== BioMapSatWeb demo — Manaus -> Brasília (classe C2) ==")
    for sat in sats:
        vis = constellation.visible(manaus, sat)
        print(f"  {sat.node_id:8s} lat={sat.lat:8.2f} lon={sat.lon:8.2f} visada_manaus={vis}")

    decision = router.route(pkt, manaus, sats, brasilia)
    print(f"\nPróximo salto: {decision.next_node}")
    print(f"Latência prevista: {decision.latency_ms} ms")
    print(f"Fila DTN (sem visada): {decision.queued_dtn}")
    print(f"Rota: {' -> '.join(decision.route)}")

    anchor = ledger.anchor()
    print(f"\nLedger: {len(ledger.events)} eventos; raiz={anchor.root_hex[:16]}...")

    print("\n== Teste de soberania: nó estrangeiro deve ser bloqueado ==")
    foreign = Node("SAT-FOR-01", "US", 30.0, -100.0, 550_000.0)
    router.set_link_state(LinkState(foreign.node_id, contact=True))
    decision = router.route(pkt, manaus, sats + [foreign], brasilia)
    if decision.next_node == foreign.node_id:
        print("FALHA: pacote soberano aceitou rota estrangeira!")
    else:
        print(f"Pacote roteado via {decision.next_node}; nó estrangeiro nunca escolhido.")
        viol = guard.violations[-1] if guard.violations else None
        if viol:
            print(f"Violação registrada para auditoria: {viol['event_type']} "
                  f"(nó tentado: {viol['attempted_node']})")


if __name__ == "__main__":
    main()
