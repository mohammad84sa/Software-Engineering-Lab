"""Network capture and packet inspection, shared by the GUI and CLI."""
from __future__ import annotations

import csv
import importlib
import random
import threading
import math
import time
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path
from typing import Callable, Iterable

PACKET_LIMIT = 100
PROTOCOL_NAMES = {1: "ICMP", 2: "IGMP", 6: "TCP", 17: "UDP",
                  41: "IPv6", 47: "GRE", 50: "ESP", 51: "AH",
                  58: "ICMPv6", 89: "OSPF", 132: "SCTP"}
IPV6_EXTENSIONS = {0, 43, 44, 60, 135, 139, 140}


class CaptureError(RuntimeError):
    """An actionable error related to a capture dependency or interface."""


@dataclass(frozen=True)
class Interface:
    identifier: str
    name: str
    description: str
    ip: str


@dataclass(frozen=True)
class PacketInfo:
    number: int
    timestamp: str
    source_ip: str | None
    destination_ip: str | None
    protocol: str
    source_port: int | None
    destination_port: int | None
    size_bytes: int

    def display_row(self) -> tuple[str | int, ...]:
        """Keep missing values distinguishable from legitimate port 0."""
        return tuple("-" if value is None else value
                     for value in (self.number, self.timestamp, self.source_ip,
                                   self.destination_ip, self.protocol,
                                   self.source_port, self.destination_port,
                                   self.size_bytes))


def require_scapy():
    """Import lazily, so demo mode and unit tests need no capture driver."""
    try:
        return importlib.import_module("scapy.all")
    except PermissionError as exc:
        raise CaptureError("Network access denied. Check adapter permissions or run as Administrator.") from exc
    except (ImportError, OSError) as exc:
        raise CaptureError(
            "Scapy is unavailable. Run: py -m pip install -r requirements.txt. "
            "On Windows, install Npcap as well."
        ) from exc


def list_interfaces() -> list[Interface]:
    """Get actual interfaces from Scapy, including Wi-Fi, Ethernet and loopback."""
    scapy = require_scapy()
    try:
        scapy.conf.ifaces.reload()
        interfaces = []
        for device in scapy.conf.ifaces.values():
            identifier = str(device.network_name or device.name)
            interfaces.append(Interface(identifier, str(device.name),
                                        str(device.description or device.name),
                                        str(device.ip or "-")))
        return sorted(interfaces, key=lambda item: (item.name.casefold(), item.identifier))
    except Exception as exc:
        raise CaptureError(f"Unable to list interfaces: {exc}") from exc


def inspect_packet(packet, number: int, scapy=None) -> PacketInfo:
    """Extract outer network-layer metadata only; never retain raw payloads.

    Inspect the first IP/IPv6/ARP header, not a quoted inner packet inside ICMP
    or a tunneled IP packet. IPv6 extension headers are traversed for ports.
    """
    s = scapy if scapy is not None else require_scapy()
    layer = packet
    while not isinstance(layer, (s.IP, s.IPv6, s.ARP, s.NoPayload)):
        layer = layer.payload

    source = destination = None
    protocol = "Other"
    sport = dport = None
    if isinstance(layer, s.ARP):
        if int(layer.ptype) == 0x0800:
            source, destination = str(layer.psrc), str(layer.pdst)
        protocol = "ARP"
    elif isinstance(layer, (s.IP, s.IPv6)):
        source, destination = str(layer.src), str(layer.dst)
        is_v6 = isinstance(layer, s.IPv6)
        protocol_number = int(layer.nh if is_v6 else layer.proto)
        transport = layer.payload
        # The next-header field moves through IPv6 extension headers.
        if is_v6:
            while protocol_number in IPV6_EXTENSIONS and hasattr(transport, "nh"):
                protocol_number = int(transport.nh)
                transport = transport.payload
        protocol = PROTOCOL_NAMES.get(protocol_number, f"IP {protocol_number}")
        # Non-initial fragments may not have a decoded transport header.
        if isinstance(transport, (s.TCP, s.UDP, s.SCTP)):
            if protocol_number in (6, 17, 132):
                sport, dport = int(transport.sport), int(transport.dport)

    timestamp = datetime.fromtimestamp(float(packet.time)).strftime("%H:%M:%S.%f")[:-3]
    return PacketInfo(number, timestamp, source, destination, protocol,
                      sport, dport, len(packet.original) if packet.original else len(packet))


def capture_packets(
    interface: Interface,
    on_packet: Callable[[PacketInfo], None],
    stop: threading.Event,
    *,
    timeout: float | None = None,
    limit: int = PACKET_LIMIT,
) -> int:
    """Passively capture up to limit packets, with bounded cancellation latency.

    Open one socket and poll it in short intervals, without retaining packets.
    No packet injection, promiscuous mode, payload output or DNS lookups.
    """
    if limit <= 0 or (timeout is not None and (not math.isfinite(timeout) or timeout <= 0)):
        raise ValueError("limit and timeout must be positive")
    scapy = require_scapy()
    count = 0
    callback_error: Exception | None = None
    deadline = None if timeout is None else time.monotonic() + timeout

    def receive(packet):
        nonlocal count, callback_error
        if stop.is_set() or count >= limit or callback_error is not None:
            return
        try:
            on_packet(inspect_packet(packet, count + 1, scapy))
            count += 1
        except Exception as exc:
            # Scapy can swallow callback exceptions and close its socket.
            # Report such an error explicitly after the current sniff returns.
            callback_error = exc

    if stop.is_set():
        return 0
    listener = None
    try:
        listener = scapy.conf.L2listen(iface=interface.identifier, promisc=False)
        while count < limit and not stop.is_set():
            interval = 0.5
            if deadline is not None:
                interval = min(interval, deadline - time.monotonic())
                if interval <= 0:
                    break
            scapy.sniff(opened_socket=listener, count=limit - count,
                        timeout=interval, store=False, prn=receive, chainCC=True,
                        stop_filter=lambda _: stop.is_set() or callback_error is not None)
            if callback_error is not None:
                raise callback_error
            if listener.closed:
                raise OSError("Capture socket closed unexpectedly.")
    except KeyboardInterrupt:
        stop.set()
    except Exception as exc:
        raise CaptureError(
            f"Capture failed on {interface.name}: {exc}\n"
            "On Windows, install Npcap and open CMD as Administrator. "
            "Verify that the selected adapter is active."
        ) from exc
    finally:
        if listener is not None:
            listener.close()
    return count


def demo_packets(limit: int = PACKET_LIMIT) -> Iterable[PacketInfo]:
    """Deterministic, explicitly synthetic metadata for offline demonstrations."""
    rng = random.Random(42)
    for index in range(1, limit + 1):
        protocol = rng.choices(["TCP", "UDP", "ICMP", "ARP", "ICMPv6"],
                               weights=[55, 25, 10, 5, 5])[0]
        if protocol == "ICMPv6":
            src, dst = "2001:db8::1", "2001:db8::2"
        else:
            src, dst = f"192.0.2.{rng.randint(2, 20)}", f"198.51.100.{rng.randint(2, 20)}"
        has_ports = protocol in ("TCP", "UDP")
        sport = rng.randint(49152, 65535) if has_ports else None
        dport = (443 if protocol == "TCP" else 53) if has_ports else None
        size = rng.randint(64, 1514) if has_ports else (42 if protocol == "ARP" else 98)
        yield PacketInfo(index, f"12:00:{(index-1)//20:02d}.{((index-1)%20)*50:03d}",
                         src, dst, protocol, sport, dport, size)


def export_csv(path: str | Path, packets: Iterable[PacketInfo], *, mode: str) -> None:
    """Export only metadata and mark whether the data was live or synthetic."""
    if mode not in ("live", "demo"):
        raise ValueError("mode must be live or demo")
    from dataclasses import astuple
    with Path(path).open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["mode", *(field.name for field in fields(PacketInfo))])
        for packet in packets:
            writer.writerow([mode, *astuple(packet)])
