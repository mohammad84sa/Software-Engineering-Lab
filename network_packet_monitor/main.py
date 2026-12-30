"""Terminal interface. Run: python main.py --help"""
from __future__ import annotations

import argparse
import sys
import threading
import math
from collections import Counter

from network import (PACKET_LIMIT, CaptureError, Interface, PacketInfo,
                     capture_packets, demo_packets, export_csv, list_interfaces)


def show_interfaces(interfaces: list[Interface]) -> None:
    print("\nAvailable network interfaces:")
    for index, interface in enumerate(interfaces, 1):
        print(f"  [{index}] {interface.name} | {interface.ip} | {interface.description}")


def choose_interface(interfaces: list[Interface], choice: int | None) -> Interface:
    if not interfaces:
        raise CaptureError("No network interfaces were found.")
    while choice is None:
        try:
            candidate = int(input("\nSelect an interface number: "))
            if not 1 <= candidate <= len(interfaces):
                raise ValueError
            choice = candidate
        except ValueError:
            print("Enter a valid number from the list.")
        except (EOFError, KeyboardInterrupt) as exc:
            raise CaptureError("Interface selection cancelled.") from exc
    if not 1 <= choice <= len(interfaces):
        raise CaptureError(f"Interface number must be between 1 and {len(interfaces)}.")
    return interfaces[choice - 1]


def print_header() -> None:
    print(f"\n{'#':>3}  {'TIME':12} {'SOURCE IP':39} {'DESTINATION IP':39} "
          f"{'PROTOCOL':9} {'SRC PORT':>8} {'DST PORT':>8} {'BYTES':>6}")
    print("-" * 140)


def print_packet(packet: PacketInfo) -> None:
    n, stamp, src, dst, protocol, sport, dport, size = packet.display_row()
    print(f"{n:>3}  {stamp:12} {src:39} {dst:39} {protocol:9} "
          f"{sport:>8} {dport:>8} {size:>6}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="DEV LAB | Network Packet Monitor")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="List network interfaces and exit")
    mode.add_argument("--demo", action="store_true", help="Use 100 synthetic packets; no network access")
    parser.add_argument("--interface", type=int, metavar="N", help="Select interface number from --list")
    parser.add_argument("--timeout", type=float, metavar="SECONDS", help="Optional live capture time limit")
    parser.add_argument("--csv", metavar="PATH", help="Export metadata after capture")
    args = parser.parse_args()
    if args.timeout is not None and (not math.isfinite(args.timeout) or args.timeout <= 0):
        parser.error("--timeout must be positive")
    if args.demo and (args.interface is not None or args.timeout is not None):
        parser.error("--demo cannot be combined with live capture options")
    if args.list and any(value is not None for value in (args.interface, args.timeout, args.csv)):
        parser.error("--list cannot be combined with capture options")

    packets: list[PacketInfo] = []
    def on_packet(packet: PacketInfo) -> None:
        packets.append(packet)
        print_packet(packet)

    try:
        print("=" * 72 + "\nDEV LAB / EXERCISE 02 / NETWORK PACKET MONITOR\n" + "=" * 72)
        if args.demo:
            print("DEMO MODE — synthetic data only (not real network traffic).")
            print_header()
            for item in demo_packets():
                on_packet(item)
        else:
            interfaces = list_interfaces()
            show_interfaces(interfaces)
            if args.list:
                return 0
            interface = choose_interface(interfaces, args.interface)
            print(f"\nLIVE: {interface.name} | Waiting for {PACKET_LIMIT} packets. Ctrl+C to stop.")
            print_header()
            capture_packets(interface, on_packet, threading.Event(), timeout=args.timeout)

        counts = Counter(packet.protocol for packet in packets)
        print(f"\nCaptured/displayed: {len(packets)}/{PACKET_LIMIT} | "
              f"Total captured bytes: {sum(p.size_bytes for p in packets)}")
        print("Protocols: " + (", ".join(f"{key}: {value}" for key, value in counts.items()) or "-"))
        if len(packets) < PACKET_LIMIT:
            print("Capture ended early. The table contains only the packets actually obtained.")
        if args.csv:
            export_csv(args.csv, packets, mode="demo" if args.demo else "live")
            print(f"CSV exported: {args.csv}")
        return 0
    except (CaptureError, OSError) as exc:
        print(f"\nError: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
