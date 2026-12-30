"""Offline unit tests; real Scapy decoding tests run when Scapy is installed."""
from __future__ import annotations

import csv
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import network
from main import choose_interface
from network import (PACKET_LIMIT, CaptureError, Interface, PacketInfo,
                     capture_packets, demo_packets, export_csv, inspect_packet)


class MetadataTests(unittest.TestCase):
    def test_demo_has_100_numbered_packets(self):
        packets = list(demo_packets())
        self.assertEqual(len(packets), 100)
        self.assertEqual([p.number for p in packets], list(range(1, 101)))
        self.assertEqual(packets, list(demo_packets()))

    def test_demo_has_valid_metadata(self):
        packets = list(demo_packets())
        self.assertTrue({"TCP", "UDP", "ICMP", "ARP"}.issubset({p.protocol for p in packets}))
        for packet in packets:
            self.assertGreater(packet.size_bytes, 0)
            if packet.protocol in {"TCP", "UDP"}:
                self.assertIsNotNone(packet.source_port)
                self.assertIsNotNone(packet.destination_port)
            else:
                self.assertIsNone(packet.source_port)
                self.assertIsNone(packet.destination_port)

    def test_missing_fields_and_port_zero_are_distinct(self):
        packet = PacketInfo(1, "12:00:00.000", None, None, "UDP", 0, None, 42)
        self.assertEqual(packet.display_row(),
                         (1, "12:00:00.000", "-", "-", "UDP", 0, "-", 42))

    def test_csv_has_100_rows_and_demo_marker(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "packets.csv"
            export_csv(path, demo_packets(), mode="demo")
            with path.open(encoding="utf-8-sig", newline="") as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 100)
            self.assertEqual(rows[0]["number"], "1")
            self.assertTrue(all(row["mode"] == "demo" for row in rows))
            self.assertEqual(rows[-1]["number"], "100")

    def test_interface_selection_checks_bounds(self):
        items = [Interface("eth0", "Ethernet", "Adapter", "192.0.2.2")]
        self.assertEqual(choose_interface(items, 1), items[0])
        with self.assertRaises(CaptureError):
            choose_interface(items, 0)
        with self.assertRaises(CaptureError):
            choose_interface(items, 2)


class CaptureControlTests(unittest.TestCase):
    def setUp(self):
        self.interface = Interface("test-adapter", "Test", "Test adapter", "-")
        self.scapy = Mock()
        self.listener = self.scapy.conf.L2listen.return_value
        self.listener.closed = False
        self.stop = threading.Event()

    def test_capture_stops_at_exactly_100_and_closes_socket(self):
        sample = next(iter(demo_packets()))
        def sniff(**kwargs):
            for _ in range(kwargs["count"]):
                kwargs["prn"](object())
        self.scapy.sniff.side_effect = sniff
        seen = []
        with patch.object(network, "require_scapy", return_value=self.scapy), \
             patch.object(network, "inspect_packet", return_value=sample):
            result = capture_packets(self.interface, seen.append, self.stop)
        self.assertEqual(result, PACKET_LIMIT)
        self.assertEqual(len(seen), 100)
        self.scapy.conf.L2listen.assert_called_once_with(iface="test-adapter", promisc=False)
        self.listener.close.assert_called_once()
        self.assertFalse(self.scapy.sniff.call_args.kwargs["store"])

    def test_cancel_during_idle_capture(self):
        def sniff(**kwargs):
            self.stop.set()
        self.scapy.sniff.side_effect = sniff
        with patch.object(network, "require_scapy", return_value=self.scapy):
            result = capture_packets(self.interface, lambda _: None, self.stop)
        self.assertEqual(result, 0)
        self.listener.close.assert_called_once()

    def test_error_closes_socket(self):
        self.scapy.sniff.side_effect = OSError("permission denied")
        with patch.object(network, "require_scapy", return_value=self.scapy):
            with self.assertRaisesRegex(CaptureError, "Npcap"):
                capture_packets(self.interface, lambda _: None, self.stop)
        self.listener.close.assert_called_once()

    def test_keyboard_interrupt_gracefully_stops(self):
        self.scapy.sniff.side_effect = KeyboardInterrupt
        with patch.object(network, "require_scapy", return_value=self.scapy):
            result = capture_packets(self.interface, lambda _: None, self.stop)
        self.assertEqual(result, 0)
        self.assertTrue(self.stop.is_set())
        self.assertTrue(self.scapy.sniff.call_args.kwargs["chainCC"])
        self.listener.close.assert_called_once()

    def test_nonfinite_timeout_rejected(self):
        for timeout in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                capture_packets(self.interface, lambda _: None, self.stop, timeout=timeout)

    def test_invalid_limit_rejected(self):
        with self.assertRaises(ValueError):
            capture_packets(self.interface, lambda _: None, self.stop, limit=0)


try:
    import scapy.all as s
except (ImportError, OSError):
    s = None


@unittest.skipIf(s is None, "Scapy is unavailable or OS access is restricted")
class ScapyDecodingTests(unittest.TestCase):
    def test_tcp_ipv4(self):
        raw = s.Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02")/s.IP(src="192.0.2.1", dst="198.51.100.2")/s.TCP(sport=12345, dport=443)/s.Raw(b"hello")
        raw = s.Ether(bytes(raw))
        info = inspect_packet(raw, 1)
        self.assertEqual((info.source_ip, info.destination_ip, info.protocol),
                         ("192.0.2.1", "198.51.100.2", "TCP"))
        self.assertEqual((info.source_port, info.destination_port), (12345, 443))
        self.assertEqual(info.size_bytes, len(raw))

    def test_udp_ipv6(self):
        raw = s.Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02")/s.IPv6(src="2001:db8::1", dst="2001:db8::2")/s.UDP(sport=0, dport=53)
        raw = s.Ether(bytes(raw))
        info = inspect_packet(raw, 2)
        self.assertEqual((info.protocol, info.source_port, info.destination_port), ("UDP", 0, 53))
        self.assertEqual(info.source_ip, "2001:db8::1")

    def test_ipv6_extension_header(self):
        raw = s.IPv6(src="2001:db8::1", dst="2001:db8::2")/s.IPv6ExtHdrHopByHop()/s.UDP(sport=1234, dport=53)
        info = inspect_packet(raw, 1)
        self.assertEqual((info.protocol, info.source_port, info.destination_port), ("UDP", 1234, 53))

    def test_icmp_does_not_inherit_ports_from_quoted_packet(self):
        raw = s.IP(src="192.0.2.1", dst="198.51.100.2")/s.ICMP(type=3)/s.IP(src="198.51.100.2", dst="192.0.2.1")/s.TCP()
        info = inspect_packet(raw, 3)
        self.assertEqual(info.protocol, "ICMP")
        self.assertIsNone(info.source_port)
        self.assertIsNone(info.destination_port)

    def test_icmpv6(self):
        raw = s.IPv6(src="2001:db8::1", dst="2001:db8::2")/s.ICMPv6EchoRequest()
        info = inspect_packet(raw, 4)
        self.assertEqual(info.protocol, "ICMPv6")
        self.assertIsNone(info.destination_port)

    def test_arp(self):
        raw = s.Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02")/s.ARP(hwsrc="02:00:00:00:00:01", hwdst="00:00:00:00:00:00", psrc="192.0.2.1", pdst="192.0.2.2")
        info = inspect_packet(raw, 5)
        self.assertEqual((info.protocol, info.source_ip, info.destination_ip),
                         ("ARP", "192.0.2.1", "192.0.2.2"))
        self.assertIsNone(info.source_port)

    def test_non_ip_packet(self):
        raw = s.Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02", type=0x88B5)/s.Raw(b"example")
        info = inspect_packet(raw, 6)
        self.assertEqual(info.protocol, "Other")
        self.assertIsNone(info.source_ip)
        self.assertIsNone(info.destination_ip)


if __name__ == "__main__":
    unittest.main()
