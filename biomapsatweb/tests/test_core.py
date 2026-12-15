"""Testes do núcleo BioMapSatWeb: pacote, guard, roteador, ledger e simulador."""

from __future__ import annotations

import unittest

from core.guard import Guard, GuardViolation, Node
from core.geo_router import GeoRouter, LinkState
from core.ledger import Ledger
from core.packet import BSWPacket, QoSClass, SovereigntyMeta, parse
from sim.orbital import Constellation, latency_ms


def make_packet(**overrides) -> BSWPacket:
    defaults = dict(
        qos_class=QoSClass.ALERTA,
        source_node_id=b"SENSOR-SABER-01\x00",
        dest_node_id=b"C2-TORCHX-01\x00\x00\x00\x00",
        timestamp_ns=1_767_225_600_123_456_789,
        payload=b'{"tipo": "DETECCAO"}',
        sovereignty=SovereigntyMeta(),
    )
    defaults.update(overrides)
    pkt = BSWPacket(**defaults)
    pkt.sign()
    return pkt


class TestPacket(unittest.TestCase):
    def test_roundtrip(self) -> None:
        pkt = make_packet()
        data = pkt.serialize()
        restored = parse(data)
        self.assertEqual(restored.payload, pkt.payload)
        self.assertEqual(restored.qos_class, QoSClass.ALERTA)
        self.assertEqual(restored.sovereignty.classification, "SOBERANO")
        self.assertTrue(restored.verify())

    def test_tamper_payload_fails(self) -> None:
        data = bytearray(make_packet().serialize())
        data[-1] ^= 0xFF
        with self.assertRaises(ValueError):
            parse(bytes(data))

    def test_invalid_signature_fails(self) -> None:
        pkt = make_packet()
        data = pkt.serialize()
        tampered = bytearray(data)
        tampered[84] ^= 0xFF  # corrompe o primeiro byte da assinatura
        pkt2 = parse(bytes(tampered), verify_signature=False)
        self.assertFalse(pkt2.verify())


class TestGuard(unittest.TestCase):
    def setUp(self) -> None:
        self.guard = Guard()

    def test_ground_station_brazil_ok(self) -> None:
        br = Node("GW-MANAUS", "BR", -3.119, -60.0217, 80.0, is_ground_station=True)
        self.assertTrue(self.guard.check_node(make_packet(), br))

    def test_ground_station_foreign_blocked(self) -> None:
        us = Node("GW-MIAMI", "US", 25.7617, -80.1918, 2.0, is_ground_station=True)
        with self.assertRaises(GuardViolation):
            self.guard.check_node(make_packet(), us)

    def test_leo_transit_allowed_operator_br(self) -> None:
        leo = Node("LEO-01", "BR", 40.0, -100.0, 550_000.0)
        self.assertTrue(self.guard.check_node(make_packet(), leo))

    def test_foreign_operator_orbital_blocked(self) -> None:
        foreign = Node("SAT-FOR-01", "US", 0.0, -60.0, 550_000.0)
        with self.assertRaises(GuardViolation):
            self.guard.check_node(make_packet(), foreign)

    def test_filter_candidates_records_violation(self) -> None:
        nodes = [
            Node("GW-MANAUS", "BR", -3.119, -60.0217, 80.0, is_ground_station=True),
            Node("GW-MIAMI", "US", 25.7617, -80.1918, 2.0, is_ground_station=True),
        ]
        allowed = self.guard.filter_candidates(make_packet(), nodes)
        self.assertEqual([n.node_id for n in allowed], ["GW-MANAUS"])
        self.assertEqual(len(self.guard.violations), 1)
        self.assertEqual(self.guard.violations[0]["event_type"], "GUARD_VIOLATION")


class TestRouter(unittest.TestCase):
    def test_prefers_contact_node(self) -> None:
        guard = Guard()
        router = GeoRouter(guard)
        src = Node("GW-MANAUS", "BR", -3.119, -60.0217, 80.0, is_ground_station=True)
        dst = Node("GW-BRASILIA", "BR", -15.7942, -47.8822, 1100.0, is_ground_station=True)
        geo = Node("SGDC", "BR", 0.0, -75.0, 35_786_000.0)
        leo = Node("LEO-06", "BR", -43.0, -76.8, 550_000.0)
        router.set_link_state(LinkState("SGDC", contact=True))
        router.set_link_state(LinkState("LEO-06", contact=False))
        decision = router.route(make_packet(qos_class=QoSClass.C2), src, [geo, leo], dst)
        self.assertEqual(decision.next_node, "SGDC")
        self.assertFalse(decision.queued_dtn)

    def test_no_contact_queues_dtn(self) -> None:
        guard = Guard()
        router = GeoRouter(guard)
        src = Node("GW-REMOTA", "BR", -5.0, -65.0, 80.0, is_ground_station=True)
        dst = Node("GW-BRASILIA", "BR", -15.7942, -47.8822, 1100.0, is_ground_station=True)
        leo = Node("LEO-01", "BR", 40.0, -100.0, 550_000.0)
        router.set_link_state(LinkState("LEO-01", contact=False))
        decision = router.route(make_packet(), src, [leo], dst)
        self.assertTrue(decision.queued_dtn)
        self.assertFalse(decision.forwarded)

    def test_ttl_expired(self) -> None:
        router = GeoRouter(Guard())
        src = Node("GW-MANAUS", "BR", -3.119, -60.0217, 80.0, is_ground_station=True)
        dst = Node("GW-BRASILIA", "BR", -15.7942, -47.8822, 1100.0, is_ground_station=True)
        leo = Node("LEO-01", "BR", 0.0, -70.0, 550_000.0)
        with self.assertRaises(RuntimeError):
            router.route(make_packet(ttl_hops=0), src, [leo], dst)


class TestLedger(unittest.TestCase):
    def test_append_anchor_and_inclusion(self) -> None:
        ledger = Ledger(anchor_interval=4)
        for i in range(8):
            ledger.append("ROUTE_DECISION", node_id=f"N{i}", packet_hash=f"h{i}", policy="geofence")
        self.assertEqual(len(ledger.anchors), 2)
        anchor = ledger.anchors[0]
        self.assertTrue(ledger.verify_anchor(anchor))

        event = ledger.events[3]
        proof = ledger.inclusion_proof(3)
        self.assertTrue(ledger.verify_inclusion(event, 3, proof))

    def test_tampered_event_fails_verification(self) -> None:
        ledger = Ledger(anchor_interval=4)
        for i in range(4):
            ledger.append("ROUTE_DECISION", node_id=f"N{i}", packet_hash=f"h{i}")
        forged = dict(ledger.events[1])
        forged["packet_hash"] = "manipulado"
        proof = ledger.inclusion_proof(1)
        self.assertFalse(ledger.verify_inclusion(forged, 1, proof))

    def test_anchor_signature_required(self) -> None:
        ledger = Ledger(anchor_interval=8)
        ledger.append("ROUTE_DECISION", node_id="N0", packet_hash="h0")
        anchor = ledger.anchor()
        anchor.signature = b""
        self.assertFalse(ledger.verify_anchor(anchor))


class TestSim(unittest.TestCase):
    def test_constellation_reference(self) -> None:
        constellation = Constellation.brazil_reference()
        self.assertEqual(len(constellation.satellites), 7)
        geo = constellation.satellites[0]
        lat, lon, alt = geo.position_at(0)
        self.assertEqual((lat, round(lon), alt), (0.0, -75, 35_786_000))

    def test_latency_geoshort_bounds(self) -> None:
        constellation = Constellation.brazil_reference()
        sats = constellation.positions_at(0)
        leo = [s for s in sats if s.altitude_m < 1_000_000][0]
        geo = [s for s in sats if s.altitude_m > 1_000_000][0]
        self.assertLess(latency_ms(leo, geo), 200.0)
        self.assertGreater(latency_ms(leo, geo), 5.0)


if __name__ == "__main__":
    unittest.main()
